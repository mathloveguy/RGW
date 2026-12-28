// Equilibrium pressure cuts for an isothermal lump with a rigid gas space.
// Units: kelvin, kPa, mol/kg, kJ/kg. No measured cycling is implied.
#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

namespace eq {
using std::exp; using std::log; using std::pow;
using std::min; using std::max;
constexpr double R=.008314462618, Tref=298.15, atm=101.325, MW=.0440095;
constexpr double voidM3=1./476-1./1123.1;   // open gas volume per kg dry solid
constexpr int nmax=64;
struct Site {double z,h,q;};
struct Data {
    std::vector<Site> s;
    double cap,z1,h1,ext;
    double additionalVoid=0.;   // m3/kg of communicating header space
    int hill=1; // changed only for the prospective material study
    explicit Data(std::string directory="."){
        std::ifstream c(directory+"/sites.csv"), w(directory+"/layers.csv");
        std::string line; char comma;
        std::getline(c,line); std::getline(w,line);
        for(Site a; c>>a.z>>comma>>a.h>>comma>>a.q;) s.push_back(a);
        if(!(w>>cap>>comma>>z1>>comma>>h1>>comma>>ext)||s.empty()||s.size()>nmax)
            throw std::runtime_error("Check sites.csv and layers.csv");
    }
};
struct Mix { double m,k,dh; };
constexpr Mix variants[]={{0,0,0},{1,8,0},{2,16,0},{1,8,30}};
inline double psat(double t){
    double d=1-t/647.096, r=std::sqrt(d),v=d*d*d;
    return 22064.*exp((647.096/t)*(-7.85951783*d+1.84408259*d*r-11.7866497*v+
                              22.6807411*v*r-15.9618719*v*d+1.80122502*v*r*v*d));
}
inline double latent(double t){return R*t*t*log(psat(t+.01)/psat(t-.01))/.02;}
inline double sens(double t){return 32300./t+.001135*t*t+.994*t;}
struct Mol {
    double c,w,i;
    double total() const {return c+w+i;}
    Mol operator*(double f) const {return {c*f,w*f,i*f};}
    Mol operator+(const Mol& x)const{return {c+x.c,w+x.w,i+x.i};}
    Mol operator-(const Mol& x)const{return {c-x.c,w-x.w,i-x.i};}
};
struct Eq {
    Mol p,n;
    double energy;
    double a,b,d,hc,hw; // symmetric response wrt log p
};
struct Temp {
    const Data& f; Mix mix;
    double t,sat,L,gas,kn,y0,b1,l2;
    alignas(64) double bc[nmax];
    Temp(const Data& D,int v,double T):f(D),mix(variants[v]),t(T){
        double x=(1/t-1/Tref)/R;
        sat=psat(t); L=latent(t); gas=(voidM3+D.additionalVoid)/(R*t);
        // Weak aggregated air Henry slope, reference order 0.009 mol/kg/bar.
        kn=9.e-5*exp(16*x);
        y0=mix.k*exp(mix.dh*x); b1=exp(f.z1+f.h1*x); l2=f.ext/sat;
        for(size_t i=0;i<f.s.size();i++) bc[i]=exp(f.s[i].z+f.s[i].h*x);
    }
    Eq state(Mol p,double extra=0)const{
        const double act=p.w/sat, y=y0*(mix.m==2?act*act:act);
        const double ow=1./(1.+y), frac=mix.m*y*ow, z=p.c*(1.+y);
        double c=0,h=0,dc=0,dhc=0;
        for(size_t i=0;i<f.s.size();i++){
            double u=z*bc[i];
            for(int j=1;j<f.hill;j*=2)u*=u; // powers of two
            const double inv=1./(1.+u);
            const double n=f.s[i].q*u*inv;
            c+=n; h+=n*f.s[i].h; dc+=f.hill*n*inv; dhc+=f.hill*n*inv*f.s[i].h;
        }
        const double l=l2*p.w, inv=1./(1.-l), k=b1*p.w;
        const double theta=k/(1.-l+k), first=f.cap*theta, layers=first*inv;
        const double w=c*frac+layers;
        const double dw=frac*frac*dc + mix.m*frac*ow*c + layers*(1-theta+l)*inv;
        h+=c*y*ow*(mix.m*L+mix.dh)+first*f.h1+(layers-first)*L+16*kn*p.i;
        const double g=gas+extra;
        const double hf=mix.m*L+mix.dh;
        const double xc=dhc+dc*y*ow*hf;
        const double xw=frac*xc+c*frac*ow*hf+
                   layers*((1.-theta)*(f.h1+L*l*inv)+L*l*inv);
        return {p,{c+g*p.c,w+g*p.w,(g+kn)*p.i},h,dc+g*p.c,frac*dc,dw+g*p.w,xc,xw};
    }
    Eq flash(Mol n,Mol p,double extra=0)const{
        p.i=n.i/(gas+kn+extra);
        p.w=std::min(p.w,sat*1.02);
        for(int k=0;k<70;k++){
            Eq r=state(p,extra);
            double x=n.c-r.n.c, y=n.w-r.n.w;
            if(std::abs(x)+std::abs(y)<2e-11) return r;
            double det=r.a*r.d-r.b*r.b;
            double u=(r.d*x-r.b*y)/det, v=(r.a*y-r.b*x)/det;
            double q=max(1.,max(std::abs(u),std::abs(v))/1.5);
            p.c*=exp(u/q); p.w=min(1.20*sat,p.w*exp(v/q));
        }
        throw std::runtime_error("flash outside vapor model");
    }
    double U(const Eq& r)const{
        Mol n=r.n;
        return sens(t)+(.040*n.c+.034*n.w+.029*n.i)*(t-Tref)
                    -r.energy-(voidM3+f.additionalVoid)*r.p.total();
    }
};
inline double wetWork(Mol n,double p,double cold){
    // Reversible isothermal work of a vent cut cooled to 'cold' K.
    if(p>=atm) return 0.;
    double gas=n.i+n.c, r=n.w/gas, s=psat(cold);
    double dew=r<1e-13?atm:s*(1.+1./r);
    double split=max(p,min(atm,dew));
    double low=(1.+r)*log(split/p);
    double high=split>=atm?0.:log((atm-s)/(split-s));
    return gas*R*cold*(low+high);
}
struct Meter {
    Mol out{0,0,0};
    double Q=0,W=0,minP=1.e8,vol=0,ln=0,pre=0;
    void add(Mol n,double dj,double p,double t,double cold){
        out=out+n; Q+=dj; W+=wetWork(n,p,cold);
        minP=min(p,min(atm,p)); vol+=n.total()*R*t/p;
        ln+=n.c*log(p);
        if(p>=atm) pre+=n.c;
    }
};
inline double enthalpy(Mol n,double t){
    return (.040*n.c+.034*n.w+.029*n.i)*(t-Tref);
}
inline Eq warm(const Temp& a,Eq r,const Temp& b,double& Q){
    Mol guess=r.p;
    guess.c*=exp(90*(1/a.t-1/b.t)/R); guess.w*=b.sat/a.sat;
    Eq next=b.flash(r.n,guess);
    Q+=b.U(next)-a.U(r);
    return next;
}
inline Eq draw(const Temp& a,Eq r,double dl,double cold,Meter& bill){
    double ki=a.gas+a.kn;
    Eq mid=a.flash(r.n,r.p,dl*.5);
    Mol n=mid.p*dl;
    n.i=r.n.i*(-std::expm1(-dl/ki));
    Mol end=r.n-n;
    if(end.c<=0 || end.w<=0) throw std::runtime_error("step too large");
    Mol guess{mid.p.c*mid.p.c/r.p.c,mid.p.w*mid.p.w/r.p.w,0};
    Eq next=a.flash(end,guess);
    double dq=a.U(next)-a.U(r)+enthalpy(n,a.t);
    double p=n.total()/dl;
    bill.add(n,dq,p,a.t,cold);
    return next;
}
inline double step(const Temp& t,const Eq& r,double frac){
    double v=std::min(r.n.c/r.p.c,r.n.w/r.p.w);
    if(r.n.i>1e-7) v=min(v,t.gas+t.kn);
    return frac*v;
}
inline Eq purge(const Temp& a,Eq r,double air,double cold,Meter& m,double frac){
    double l=(a.gas+a.kn)*log(r.p.i/air);
    while(l>1.e-15){
        double dl=min(l,step(a,r,frac));
        r=draw(a,r,dl,cold,m); l-=dl;
    }
    return r;
}
} // namespace eq
