"""Focused mechanical checks. Pass the compiled numerical kernel as argument."""
import sys
import numpy as np
from plate import Plan, MODULUS, NU, WIDTH, condense, contact, weights
from solid import assemble
from design import Spec
from nonlinear import Coupon, Strip, load_kernel
from challenge import PANELS


def beam():
    # Cantilever with no Poisson coupling and a uniform tip line force.
    t, L, line = 1.5, 18, .1
    expected = 4*line*L**3/(MODULUS*t**3)
    _, matrix = condense(Plan(L),1.,nu=0.)
    plate = np.mean(matrix @ (line*weights(np.arange(WIDTH+1))))
    slab = assemble(Plan(L),ny=9,nu=0.)
    _, w, C, _ = slab.boundary(angle=0.)
    solid = np.average(C @ (line*w),weights=w)
    print("Euler, plate and solid [mm]",expected,plate,solid)
    # Small shear and finite element effects allowed.
    assert abs(plate/expected-1)<.015 and abs(solid/expected-1)<.015


def patch(lib):
    rng = np.random.default_rng(519)
    dy = 2.
    strip = Strip(1.,dy,3,(.2,1.3))
    u = np.zeros((3,strip.plane))
    eps = .01
    u[:,1::3] = np.tile(np.arange(6,0,-1)*dy/2,5)*eps
    g,T,d = strip.evaluate(lib,u,MODULUS,NU)
    mu, la = MODULUS/(2*(1+NU)), MODULUS*NU/((1+NU)*(1-2*NU))
    exact = 1*dy*3*1.5*(mu+.5*la)*(eps+.5*eps**2)**2
    np.testing.assert_allclose(d,[exact,1+eps,eps+.5*eps**2],rtol=1e-10)
    print("Uniform stretch energy [N mm]",exact,d[0])
    u += rng.normal(size=u.shape)*.0005
    g,T,d = strip.evaluate(lib,u,MODULUS,NU)
    v = rng.normal(size=u.shape)
    v /= np.linalg.norm(v)
    h = 1e-6
    left,_,leftd = strip.evaluate(lib,u-h*v,MODULUS,NU,False)
    right,_,rightd = strip.evaluate(lib,u+h*v,MODULUS,NU,False)
    np.testing.assert_allclose((rightd[0]-leftd[0])/(2*h),np.sum(v*g),rtol=1e-7)
    np.testing.assert_allclose(((right-left)/(2*h)).ravel(),T @ v.ravel(),rtol=1e-7,atol=1e-7)
    np.testing.assert_allclose(T,T.T,atol=1e-10)


def limit(lib):
    spec = PANELS["R6"]
    cell = Coupon(lib,spec,ny=4)
    lin = spec.build(ny=4,nz=(1,1))
    x,wt,C,U = lin.boundary()
    np.testing.assert_allclose(wt,cell.wt)
    load = .0002
    z = .0004*np.sin(np.pi*x/8)
    f,_,d = contact(C+np.diag(1/(3*wt)),z,WIDTH*load,tol=1e-11)
    state = cell.solve(z,load=load,tol=1.e-9)
    print("Small load travel [mm]",d,state.d)
    assert abs(state.d/d-1)<.001 and np.linalg.norm(f-state.force)/np.linalg.norm(f)<.002
    work=0.
    for _,_,e,dv in lin.strains(U@f):
        work+=np.sum(MODULUS/(1+NU)*dv*(np.sum(e**2,axis=(2,3))+
                     NU/(1-2*NU)*np.trace(e,axis1=2,axis2=3)**2))
    np.testing.assert_allclose(work,f @ C @ f,rtol=1e-7)


if __name__=="__main__":
    kernel=load_kernel(sys.argv[1])
    patch(kernel)
    beam()
    limit(kernel)
