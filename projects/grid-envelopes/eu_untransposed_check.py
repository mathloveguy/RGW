#!/usr/bin/env python3
"""Independent check of EU_UNTRANSPOSED.md, the 55-home caps and single-site limits.

Purpose: recompute the numbers with separate code. It does not import eu_untransposed.py or eu_replay.py. It has its
own CSV reader, a nodal-admittance model with transformer and source, exact voltage sensitivities, its own pattern
search, and its own reduction of the published conductor matrices.
Depends on numpy, and on cable_matrices.py for the transcribed cable data only.
Run: python3 eu_untransposed_check.py European_LV_Test_Feeder_v2.zip [--random]
     (--random skips parts B3, B4 and the scaled matrices, and adds random core assignments: 20 draws for the cap and
     30 for one site, per return). Each mode takes about two minutes and 500 MB.
This is an independent AI check in floating point. It is not a proof and not an expert review: every cap is the
result of a search. It shares the note's modelling choices, including the 11 kV source X/R of 4.
"""
import contextlib
import csv
import io
import os
import sys
import time
import zipfile

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import numpy as np  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
with contextlib.redirect_stdout(io.StringIO()):
    import cable_matrices as CM  # noqa: E402

if len(sys.argv) < 2:
    sys.exit(__doc__)
T0 = time.time()
FAIL = []


def check(name, ok, detail):
    print("%s %s: %s" % ("PASS" if ok else "FAIL", name, detail), flush=True)
    if not ok:
        FAIL.append(name)


a=np.exp(2j*np.pi/3); W2=np.array([1,a*a,a])/3   # negative sequence row
SRC=1.05*416/np.sqrt(3)*np.array([1,a*a,a])
def tab(z,n):
    L=z.read('European_LV_CSV/%s.csv'%n).decode('utf-8-sig').splitlines()
    i=next(k for k,l in enumerate(L) if l.startswith('Name'))
    return [{k.strip():(v or '').strip() for k,v in r.items() if k} for r in csv.DictReader(L[i:])]
def load(path):
    z=zipfile.ZipFile(path)
    codes={r['Name']:(complex(float(r['R1']),float(r['X1'])),complex(float(r['R0']),float(r['X0']))) for r in tab(z,'LineCodes')}
    lines=[(int(r['Bus1']),int(r['Bus2']),float(r['Length'])/1000,r['LineCode']) for r in tab(z,'Lines')]
    homes=[(int(r['Bus']),'ABC'.index(r['phases']),r['Name']) for r in tab(z,'Loads')]
    return codes,lines,homes
def balanced(c):
    s=(c[1]+2*c[0])/3; m=(c[1]-c[0])/3
    return np.full((3,3),m)+(s-m)*np.eye(3)
def head():
    zt=416**2/800e3*(0.004+0.04j)
    zs=416**2/(np.sqrt(3)*11000*3000)*(1+4j)/np.sqrt(17)
    return zt*np.eye(3)+zs*(np.eye(3)-np.ones((3,3))/3)
def transfer(lines,homes,mats):
    """bus-phase voltage per ampere injected at each home, by nodal admittance solve; buses 1..906"""
    n=max(max(l[0],l[1]) for l in lines); Y=np.zeros((3*n,3*n),complex)
    def add(i,j,y):
        s=slice(3*i,3*i+3)
        Y[s,s]+=y
        if j is not None:
            t=slice(3*j,3*j+3); Y[t,t]+=y; Y[s,t]-=y; Y[t,s]-=y
    add(0,None,np.linalg.inv(head()))
    for f,t,L,c in lines: add(f-1,t-1,np.linalg.inv(mats[c]*L))
    E=np.zeros((3*n,len(homes)),complex)
    for j,(b,p,_) in enumerate(homes): E[3*(b-1)+p,j]=1
    return np.linalg.solve(Y,E)
class M:
    def __init__(s,T,homes):
        s.homes=homes; s.ph=np.array([h[1] for h in homes])
        s.row=np.array([3*(h[0]-1)+h[1] for h in homes])
        s.TL=T[s.row]; s.T2=np.tensordot(W2,T.reshape(-1,3,len(homes)),(0,1)); s.v0=SRC[s.ph]
    def cur(s,X):   # X: homes x patterns, injected W (+ export)
        V=np.repeat(s.v0[:,None],X.shape[1],1)
        for k in range(200):
            N=s.v0[:,None]+s.TL@np.conj(X/V); d=abs(N-V).max(); V=N
            if d<1e-11: break
        else: raise RuntimeError('no convergence')
        return np.conj(X/V),V
    def v2(s,X): return s.T2@s.cur(X)[0]
    def worst(s,X): 
        A=abs(s.v2(X)); return A.max(0),A.argmax(0)+1
    def grad(s,x,b):
        """d(V2 at bus b)/dx_j exactly, by solving linearised real system"""
        I,V=s.cur(x[:,None]); I=I[:,0];V=V[:,0]; n=len(x)
        # dI = conj(dx/V) - conj(x/V^2 dV); dV = TL dI
        K=-np.diag(np.conj(x/V**2)) # dI = D dx + K conj(dV)
        A=np.eye(n)-0j; B=-s.TL@K # dV - TL K conj(dV) = TL D dx
        Mx=np.block([[A.real+B.real,-A.imag+B.imag],[A.imag+B.imag,A.real-B.real]])
        R=s.TL*np.conj(1/V)[None,:]
        dV=np.linalg.solve(Mx,np.vstack([R.real,R.imag])); dV=dV[:n]+1j*dV[n:]
        return s.T2[b-1]@(np.diag(np.conj(1/V))+K@np.conj(dV))
    def candidates(s,sgn,P,nang=72):
        """vertex patterns from sensitivities at all buses at operating points 0 and half cap"""
        th=np.exp(-2j*np.pi*np.arange(nang)/nang); S=set()
        for x0 in (np.zeros(55),np.full(55,sgn*P/2)):
            I,V=s.cur(x0[:,None]); G=s.T2*np.conj(1/V[:,0])[None,:]
            for t in th:
                H=(sgn*(G*t).real>0); 
                S|={r.tobytes() for r in np.unique(H,axis=0)}
        return np.array([np.frombuffer(r,bool) for r in S],float).T
    def ascend(s,x,sgn,P,bus=None):
        """alternate exact gradient and vertex choice until fixed, then single flips"""
        w,b=s.worst(x[:,None]); w=w[0];b=b[0]
        while True:
            C=[]
            v=s.v2(x[:,None])[b-1,0]; g=(np.conj(v)*s.grad(x,b)).real*sgn
            C.append(np.where(g>0,sgn*P,0.))
            for j in range(55):
                for f in (0,.5,1):
                    y=x.copy(); y[j]=f*sgn*P; C.append(y)
            C=np.array(C).T; W,B=s.worst(C); k=W.argmax()
            if W[k]<=w+1e-12: return w,b,x
            w,b,x=W[k],B[k],C[:,k]
    def cap(s,sgn,P=650.):
        C=s.candidates(sgn,P)
        for _ in range(6):
            W=np.concatenate([s.worst(C[:,i:i+500]*sgn*P)[0] for i in range(0,C.shape[1],500)])
            best=None
            for k in np.argsort(-W)[:3]:
                r=s.ascend(C[:,k]*sgn*P,sgn,P)
                if best is None or r[0]>best[0]: best=r
            f=best[2]/(sgn*P)
            lo,hi=.5*P,2*P
            for _ in range(45):
                m=(lo+hi)/2
                if s.worst((f*sgn*m)[:,None])[0][0]>1: hi=m
                else: lo=m
            if abs(lo-P)<1e-6: break
            P=lo
        return P,best,C.shape[1]

codes,lines,homes=load(sys.argv[1]); base={k:balanced(v) for k,v in codes.items()}
def raw(nm,ret):   # own Kron-type loop reduction from the published conductor matrix (cores 1-4, concentric, ground)
    Z=np.array(CM.full(nm)); r=[3] if ret=='core n' else [3,4]
    # each phase loop returns through set r in parallel: V_i - V_ret, sum of currents zero
    k=len(Z); T=np.zeros((k,3+len(r)-1),complex)
    for i in range(3): T[i,i]=1; T[r[0],i]=-1
    for q,c in enumerate(r[1:]): T[c,3+q]=1; T[r[0],3+q]=-1
    L=T.T@Z@T
    return L[:3,:3]-(L[:3,3:]@np.linalg.solve(L[3:,3:],L[3:,:3]) if len(r)>1 else 0)
def transp(M):
    d=np.trace(M)/3; o=(M.sum()-np.trace(M))/6; return np.full((3,3),o)+(d-o)*np.eye(3)
SRCM={'4c_95_SAC_XC':'4-core 95','4c_185':'4-core 185','4c_.35':'4-core 300','4c_70':'4-core 95','4c_.1':'4-core 95','4c_.06':'4-core 95'}
def rep(ret,kind,p):
    m=dict(base)
    for c,n in SRCM.items():
        M=raw(n,ret)
        if kind=='uneven': N=base[c]+M-transp(M)
        elif kind=='matched':
            if c in('4c_70','4c_.1','4c_.06'): continue
            N=M
        elif kind=='matched2':
            if c in('4c_70','4c_.1','4c_.06'): continue
            N=base[c]+M-transp(M)
        elif kind=='scaled': N=M*(codes[c][0].real/(M.trace()/3-(M.sum()-M.trace())/6).real)
        elif kind=='scaled-tr': N=transp(M*(codes[c][0].real/(M.trace()/3-(M.sum()-M.trace())/6).real))
        m[c]=N[np.ix_(p,p)]
    return m
PERM=[(0,1,2),(0,2,1),(1,0,2),(1,2,0),(2,0,1),(2,1,0)]

par={l[1]:(l[0],l[2],l[3]) for l in lines}; kids={}
for b,(f,_,_) in par.items(): kids.setdefault(f,[]).append(b)
order=[1]
for b in order: order+=kids.get(b,[])
run={}; n=0
for b in order[1:]:
    f,_,c=par[b]
    if f in run and len(kids[f])==1 and par[f][2]==c: run[b]=run[f]
    else: run[b]=n; n+=1
hb=[h[0] for h in homes]; ph=[h[1] for h in homes]; u=SRC/abs(SRC)
def path(b):
    s=[]
    while b!=1: s.append(b); b=par[b][0]
    return s
Pt={b:path(b) for b in set(hb)|{906}}
def Zpath(b,ms,pick=None): return sum(par[e][1]*(ms[0] if pick is None else ms[pick[run[e]]])[par[e][2]] for e in Pt[b])
CORN=np.array([[i>>2&1,i>>1&1,i&1] for i in range(1,8)],float).T
def site(Zs,sgn):
    """smallest 7-corner limit at each bus, 230 V lines only"""
    Zs=np.array(Zs); v0=230*u
    def f(P):
        X=sgn*CORN[None]*P[:,:,None].transpose(0,2,1); V=np.broadcast_to(v0[None,:,None],X.shape)
        for _ in range(60): V=v0[None,:,None]+Zs@np.conj(X/V)
        return abs(np.einsum('i,nik->nk',W2,V))
    lo=np.zeros((len(Zs),7)); hi=np.full_like(lo,1.)*60000/ (abs(Zs[:,0,0]-Zs[:,0,1])/.0228)[:,None]
    for _ in range(40):
        m_=(lo+hi)/2; ok=f(m_)<1; lo=np.where(ok,m_,lo); hi=np.where(ok,hi,m_)
    return lo.min(1)

W = lambda v: " ".join("%.1f" % x for x in v)
near = lambda x, y, tol: np.abs(np.array(x) - np.array(y)).max() <= tol
ref = {}
f0 = M(transfer(lines, homes, base), homes)
rng = np.random.default_rng(1)
for s, dn, pub in ((1, "export", 660.7), (-1, "import", 638.7)):
    P, b, k = f0.cap(s)
    ref[s] = P
    on = [int((b[2][f0.ph == q] != 0).sum()) for q in range(3)]
    check("A1 transposed cap, " + dn, abs(P - pub) < .06, "%.2f W (note %.1f); worst bus %d; homes on by phase %s" % (P, pub, b[1], on))
    top = max(f0.ascend(s * P * (rng.random(55) if i % 2 else rng.integers(0, 2, 55)), s, P)[0] for i in range(25))
    top = max(top, f0.worst(s * P * rng.random((55, 4000)))[0].max())
    check("A2 attack at that cap, " + dn, top <= 1 + 1e-9, "largest |V2| %.9f V from 25 random ascents and 4000 partial-power patterns" % top)
G = f0.T2 * np.conj(1 / f0.v0)[None]
C = np.unique(np.concatenate([np.sign((G * np.exp(-1j * z)).real) for z in np.arange(0, 2 * np.pi, np.pi / 36)]), axis=0).T
lo, hi = 200., 660.
for _ in range(40):
    x = (lo + hi) / 2
    lo, hi = (x, hi) if f0.worst(C * x)[0].max() < 1 else (lo, x)
print("     for information, outside the note's definition: if homes may export and import at once the cap is about %.0f W" % lo)

F = np.array([[1, 1, 1], [1, a, a * a], [1, a * a, a]]) / 3
d = max(abs(np.diag(F @ (raw(n_, r) - transp(raw(n_, r))) @ np.linalg.inv(F))).max() for r in ("core n", "bonded") for n_ in ("4-core 95", "4-core 185", "4-core 300"))
check("B1 the uneven part leaves Z0 and Z1 unchanged", d < 1e-12, "largest change %.1e ohm/km" % d)
NOTE = {("core n", 1): (614.7, 635.3, 651.2, 651.2, 635.3, 614.7), ("core n", -1): (595.6, 609.4, 629.9, 629.9, 609.4, 595.6),
        ("bonded", 1): (624.9, 642.1, 656.8, 656.8, 642.1, 624.9), ("bonded", -1): (605.2, 615.5, 635.1, 635.1, 615.5, 605.2)}
for kind, lab in (("uneven", "B2 scenario 3"), ("matched", "B3 scenario 1"), ("matched2", "B4 scenario 2"), ("scaled", "")):
    if "--random" in sys.argv and kind != "uneven":
        continue
    for r in ("core n", "bonded"):
        ms = [M(transfer(lines, homes, rep(r, kind, p)), homes) for p in PERM]
        for s in (1, -1):
            v = [f.cap(s)[0] for f in ms]
            over = "overstatement %.2f%% to %.2f%%" % (100 * (ref[s] / max(v) - 1), 100 * (ref[s] / min(v) - 1))
            if kind == "scaled":
                print("     for information, whole matrix scaled to each code's R1, %s %+d: %s; %s" % (r, s, W(v), over))
            else:
                check("%s, %s, %s" % (lab, r, "export" if s > 0 else "import"), near(v, NOTE[r, s] if kind == "uneven" else [ref[s]] * 6, .06 if kind == "uneven" else .02), W(v) + "; " + over)

one = {s: site([Zpath(b, [base]) for b in hb], s) for s in (1, -1)}
LIM = {("core n", 1): (3.3, 8.3, 7.0, 29686, 8683, 5056), ("core n", -1): (2.8, 7.2, 6.0, 28701, 8352, 4861),
       ("bonded", 1): (2.5, 6.2, 5.2, 29949, 8825, 5150), ("bonded", -1): (2.0, 5.2, 4.3, 28947, 8484, 4948)}
for r in ("core n", "bonded"):
    for s in (1, -1):
        L = site([Zpath(b, [rep(r, "uneven", PERM[0])]) for b in hb], s)
        o = 100 * (one[s] / L - 1)
        got = [o.min(), o.max(), np.median(o)] + [L[hb.index(b)] for b in (34, 406, 899)]
        check("C1 one site, scenario 3, %s, %s" % (r, "export" if s > 0 else "import"), near(got[:3], LIM[r, s][:3], .06) and near(got[3:], LIM[r, s][3:], 1),
              "%.2f%% to %.2f%%, median %.2f%%; buses 34, 406, 899: %s W" % (*got[:3], W(got[3:])))

# Core assignment chosen separately in each cable run to raise the first-order voltage, then solved exactly.
v0 = np.array([SRC[q] for q in ph])
for r in ("core n", "bonded"):
    ms = [rep(r, "uneven", p) for p in PERM]
    best = (0, None)
    for tb in (906, 899):
        H = np.zeros((55, n, 6), complex)
        for j in range(55):
            for e in set(Pt[hb[j]]) & set(Pt[tb]):
                for k in range(6):
                    H[j, run[e], k] += par[e][1] * (W2 @ ms[k][par[e][2]][:, ph[j]])
        H /= np.conj(v0)[:, None, None]
        h0 = (W2 @ head())[ph] / np.conj(v0)
        for th in np.exp(-2j * np.pi * np.arange(36) / 36):
            for k in range(6):
                pick, old = np.full(n, k), -1
                while True:
                    g = ((h0 + H[:, np.arange(n), pick].sum(1)) * th).real
                    x = g > 0
                    if g[x].sum() <= old + 1e-15:
                        break
                    old, pick = g[x].sum(), (H[x].sum(0) * th).real.argmax(1)
                if old > best[0]:
                    best = (old, pick)

    def mixed(pick):
        L = [(l[0], l[1], l[2], (l[3], pick[run[l[1]]])) for l in lines]
        return M(transfer(L, homes, {(c, k): ms[k][c] for c in base for k in range(6)}), homes)
    f = mixed(best[1])
    v = f.cap(1)[0], f.cap(-1)[0]
    check("D1 no per-run mixture found below the worst common assignment, " + r, v[0] > min(NOTE[r, 1]) - .06 and v[1] > min(NOTE[r, -1]) - .06, "%.1f W export, %.1f W import" % v)
    if "--random" in sys.argv:
        g = np.random.default_rng(77)
        q = []
        for _ in range(20):
            f = mixed(g.integers(0, 6, n))
            q.append((100 * (ref[1] / f.cap(1)[0] - 1), 100 * (ref[-1] / f.cap(-1)[0] - 1)))
        q = np.array(q)
        print("     random runs, %s, 20 draws: export mean %.2f%% (%.2f to %.2f), import mean %.2f%% (%.2f to %.2f)" % (
            r, q[:, 0].mean(), q[:, 0].min(), q[:, 0].max(), q[:, 1].mean(), q[:, 1].min(), q[:, 1].max()), flush=True)
        for s in (1, -1):
            o = []
            for _ in range(30):
                pick = g.integers(0, 6, n)
                o.append(100 * (one[s] / site([Zpath(b, ms, pick) for b in hb], s) - 1))
            print("     random runs, one site, %s %+d, 30 draws: mean %.2f%%, largest %.2f%%" % (r, s, np.mean(o), np.max(o)), flush=True)
print("%s, %.0f s" % ("ALL PASS" if not FAIL else "FAILED: " + ", ".join(FAIL), time.time() - T0))
sys.exit(bool(FAIL))
