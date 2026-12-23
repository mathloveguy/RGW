# Julia 1.13.5. Run with the pinned packages in POWEROPTLAB.md.
using PowerOptLab, BMOPFTools, Ipopt, Printf
include(joinpath(pkgdir(PowerOptLab), "scripts", "cases", "doe_range_benchmark.jl"))

const R0 = [0.4, 0.4, 0.4, 0.4]
const UNEQUAL = [0.38, 0.40, 0.42, 0.40]
const BOUND = 856.60045
const ANGLE = 2.0943951024
const PHASES = ["1", "2", "3"]
const C_ONLY = [[0.0, 0.0, 1.0]]
const TIGHT = (; s_base=1e4, solver_options=(; tol=1e-13, constr_viol_tol=1e-13,
                                            bound_relax_factor=0.0))
const CTOL = (; solver_options=(; constr_viol_tol=1e-11))

phasor(bus, i) = complex(bus[i]["vr"], bus[i]["vi"])
seq(x) = abs(x[1] + cis(-2π/3)*x[2] + cis(2π/3)*x[3])/3

# Only the signed experiments change the benchmark. Use the upstream constructor
# afresh every time. The source remains grounded. Each phase exports 2fL and
# draws L at constant power on the very same two terminals.
function circuit(L; native=false, free=true, decimal=false, r=R0, enforce=false)
    b = doe_benchmark_case()
    net, cps = b.nets, b.connection_points
    @assert net["bus"]["src"]["perfectly_grounded_terminals"] == ["n"]
    @assert net["voltage_source"]["vs"]["v_angle"] == [0.0, -ANGLE, ANGLE]
    bus = net["bus"]["b1"]
    @assert bus["perfectly_grounded_terminals"] == ["n"] && bus["vneg_max"] == 1.0
    @assert all(net["linecode"]["lc"]["R_series_$(i)_$(i)"] == 0.4 for i in 1:4)
    if native
        @assert !free && decimal && r == R0 && enforce
        return net, cps, Dict(cp.id => L for cp in cps)
    end
    free && delete!(bus, "perfectly_grounded_terminals")
    bus["vpn_min"] = pop!(bus, "v_min")
    bus["vpn_max"] = pop!(bus, "v_max")
    enforce || delete!(bus, "vneg_max")
    decimal || (net["voltage_source"]["vs"]["v_angle"] = [0.0, -2π/3, 2π/3])
    for i in 1:4
        net["linecode"]["lc"]["R_series_$(i)_$(i)"] = r[i]
    end
    net["load"] = Dict{String,Any}("d$i" => Dict{String,Any}(
        "bus" => "b1", "terminal_map" => [string(i), "n"],
        "configuration" => "SINGLE_PHASE", "p_nom" => [L], "q_nom" => [0.0])
        for i in 1:3)
    return net, cps, Dict(cp.id => 2L for cp in cps)
end

function reference(p, source, r, free)
    if !free
        v = (230 .+ sqrt.(230^2 .+ 4 .* r[1:3] .* p)) ./ 2
        return v .* (source ./ 230)
    end
    x = copy(source)
    for _ in 1:40
        i = p ./ conj.(x)
        x = source .+ r[1:3] .* i .+ r[4]*sum(i)
    end
    i = p ./ conj.(x)
    @assert maximum(abs.(x .- source .- r[1:3] .* i .- r[4]*sum(i))) < 1e-13
    return x
end

# Do not rely on a reported margin or the optimizer's branch-current variables.
function observe(snapshot, p, source, r, free, ref)
    b = snapshot["bus"]
    vs = phasor.(Ref(b["src"]), PHASES)
    vg = phasor.(Ref(b["b1"]), PHASES)
    vn = phasor(b["b1"], "n")
    vp = vg .- vn
    i = (vg .- vs) ./ r[1:3]
    s_error = maximum(abs.(vp .* conj.(i) .- p))
    n_error = abs(vn + (free ? r[4]*sum(i) : 0))
    src_error = max(maximum(abs.(vs .- source)), abs(phasor(b["src"], "n")))
    @assert src_error < 1e-9 && all(200 .<= abs.(vp) .<= 260)
    return (seq(vp), abs(vn), s_error, n_error, maximum(abs.(vp .- ref)), src_error)
end

const HEAD = "test,limit_W,ABC,overall,context,termination,replay,max_violation,count_gt_1e-6," *
             "reference_N_V,reported_phasor_N_V,neutral_V,power_error_VA,neutral_error_V," *
             "voltage_error_V,source_error_V"

function run_case(io, label, L; tests=C_ONLY, opts=(;), native=false, free=!native,
                  decimal=native, r=R0, enforce=native)
    net, cps, caps = circuit(L; native, free, decimal, r, enforce)
    result = verify_operating_envelope(net, cps, caps; utilizations=tests, opts...)
    overall = only(result.diagnostics)["verification_outcome"]
    contexts = only(result.context_results)
    @assert length(contexts) == (tests == :corners ? 8 : length(tests))
    if tests == :corners
        @assert Set(Tuple(t.utilization) for t in contexts) ==
            Set(Iterators.product(0:1, 0:1, 0:1))
    else
        @assert [t.utilization for t in contexts] == tests
    end
    θ = decimal ? ANGLE : 2π/3
    source = 230 .* cis.([0, -θ, θ])
    false_pass = 0
    for t in contexts
        d = t.diagnostics
        u = t.utilization
        p = native ? L .* u : L .* (2 .* u .- 1)
        ref = reference(p, source, r, free)
        n = seq(ref)
        rr = get(d, "independent_replay", nothing)
        replay = isnothing(rr) ? "" : get(rr, "feasible", "")
        ctx = d["verification_verdict"]
        measures = if haskey(t.snapshot, "bus")
            m = observe(t.snapshot, p, source, r, free, ref)
            if !enforce
                @assert ctx == :passed && replay === true
                @assert m[3] < 1e-6 && m[4] < 1e-8 && m[5] < 1e-8
                @assert abs(m[1] - n) < 2e-11
            end
            m
        else
            @assert ctx != :passed
            ntuple(_ -> "", 6)
        end
        # Only count discrepancies outside a 1 microvolt comparison buffer.
        false_pass += enforce && n > 1 + 1e-6 && ctx == :passed
        println(io, join((label, L, join(Int.(u)), overall, ctx, t.termination_status,
            replay, get(d, "maximum_primal_constraint_violation", ""),
            get(d, "constraint_violation_count_above_1e_6", ""), n, measures...), ","))
    end
    println(label, " ", L, " W: ", overall, enforce ?
        " (passes above physical limit by >1 μV: $false_pass)" : " (N checked separately)")
    return result
end

function main(io)
    println(io, HEAD)
    b = doe_benchmark_case()
    allocation = solve_operating_envelope(b.nets, b.connection_points;
        security=:corners, control_policy=IssuePlusLocalLaws())
    @show allocation.total_capacity allocation.envelope
    @assert abs(only(allocation.total_capacity) - 5242.5) < 0.15

    # Run the original, unmodified example first. Only supply the requested
    # capacities and corner selector to the default verifier.
    for (label, opts) in (("default", (;)), ("ctol", CTOL), ("SI", (; per_unit=false)))
        for L in (1747.0, 1800.0)
            run_case(io, "stock-"*label, L; native=true, tests=:corners, opts)
        end
    end
    run_case(io, "stock-small", 1748.0; native=true)

    # R1 circuit with a shared return. Include both grounds and both source
    # angles. No 1 V constraint here so returned voltages can be inspected.
    run_case(io, "ground", 860.0; free=false, opts=TIGHT)
    run_case(io, "free", 860.0; opts=TIGHT)
    run_case(io, "equal", 850.0; opts=TIGHT)
    run_case(io, "unequal", 850.0; r=UNEQUAL, opts=TIGHT)
    run_case(io, "free", 1300.0; opts=TIGHT)
    for (label, decimal) in (("trig", false), ("decimal", true))
        run_case(io, label, 0.0; decimal, opts=TIGHT)
        run_case(io, label, BOUND; decimal, opts=TIGHT, tests=:corners)
    end
    # One-factor tests at the same problematic signed point.
    for (label, opts) in (("default", (;)), ("base", (; s_base=1e4)),
                          ("tol", (; solver_options=(; tol=1e-11))),
                          ("ctol", CTOL), ("SI", (; per_unit=false)))
        run_case(io, "signed-"*label, 860.0; enforce=true, opts)
    end
end

if abspath(PROGRAM_FILE) == @__FILE__
    open(main, only(ARGS), "w")
end
