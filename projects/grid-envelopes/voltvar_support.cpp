// Exact support bound for voltvar_global.py. Compile as a shared library.
// All int64 inputs are multiples of 1/S. Only this routine uses signed int128.
#include <algorithm>
#include <cstdint>
#include <cstdlib>

namespace {
using Z = int64_t;
using W = __int128;
constexpr Z S = 10000000000000LL, n = 55, d = 2*n;

bool within(const Z* v, Z count, Z limit) {
    for (Z i = 0; i < count; ++i)
        if (v[i] < -limit || v[i] > limit) return false;
    return true;
}

W mag(Z v) { return v >= 0 ? W(v) : -W(v); }
}

// For a possible violation p.J >= rhs, bound c.J + sign*f[abs(id)-1]/1000.
// The equality multiplier is lambda + gamma*shift, rounded arbitrarily.
// A valid dual inequality is enough. No LP status or residual is trusted.
extern "C" int upper(int count, int targets, int stride, int variable_size,
                     const Z* mat, const Z* cloud, const Z* lengths,
                     const Z* cost, const Z* ids, const Z* lambda, const Z* gamma,
                     const Z* planes, const Z* rhs, const Z* shifts, Z* out) {
    if (count < 1 || targets < 1 || stride < 1 || count > 5500 ||
        targets > 2718 || stride > 5000) return 1;
    if (!within(mat, d*d, S/16) || !within(cost, count*d, S) ||
        !within(planes, targets*d, S) || !within(rhs, targets, S) ||
        !within(lambda, count*d, 10000*S) || !within(gamma, count, 10000*S) ||
        !within(shifts, targets*d, S) || !within(ids, count, n) ||
        !within(cloud, n*stride*5, 2*S)) return 2;
    for (int j = 0; j < n; ++j)
        if (lengths[j] <= 0 || lengths[j] > stride) return 3;

    for (int b = 0; b < targets; ++b) for (int a = 0; a < count; ++a) {
        Z g = gamma[a], l[d], c[d];
        if (g < 0) return 4;
        W err = W(3)*g;
        for (int k = 0; k < d; ++k) {
            l[k] = lambda[a*d+k] + W(g)*shifts[b*d+k]/S;
            err += mag(l[k]);
        }
        // Truncation and input radii in units of 1/S. Each entry of
        // mat, cost and planes is uncertain by at most 1, 2 and 3 units.
        err = 4 + err/S;
        for (int k = 0; k < d; ++k) {
            W v = W(cost[a*d+k])*S + W(g)*planes[b*d+k];
            for (int j = 0; j < d; ++j) v += W(l[j])*mat[j*d+k];
            c[k] = v/S;
        }
        W total = -W(g)*rhs[b], zero = total;
        for (int k = 0; k < n; ++k) {
            const Z* vertex = cloud + 5*stride*k;
            int sign = (ids[a] == k+1) - (ids[a] == -k-1);
            W best = -(W(1)<<120), vacant = best;
            for (int j = 0; j < lengths[k]; ++j, vertex += 5) {
                W u = W(sign*(S/1000))*vertex[4] - W(l[k])*vertex[0] - W(l[k+n])*vertex[1];
                best = std::max(best, u + W(c[k])*vertex[2] + W(c[k+n])*vertex[3]);
                if (variable_size) vacant = std::max(vacant, u);
            }
            W pad = 32*(mag(l[k]) + mag(l[k+n]));
            // Each true current polygon vertex has components smaller than 2.
            total += best + pad + 32*(mag(c[k])+mag(c[k+n])) + 4*S*err;
            if (variable_size) zero += vacant + pad;
        }
        // Common nameplate scale. Take the maximum AFTER summing over homes.
        if (variable_size) total = std::max(total, zero);
        W value = total/S + (total%S > 0);
        if (value < -900000*S || value > 900000*S) return 5;
        out[b*count+a] = Z(value);
    }
    return 0;
}
