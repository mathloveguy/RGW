#pragma once
#include "face.hpp"
namespace eq {
struct Cut { Mol n; double p; };
struct Release {
    Eq hot,end;
    Meter purge,product;
    std::vector<Cut> stream;
    double heatup=0,sensible=0,maxRH=0;
};
inline void vent(const Temp& b,Eq r,double stop,double eps,double cold,bool record,Release& x){
    if(r.p.total()<=stop)throw Fault{7};
    x.maxRH=r.p.w/b.sat;
    if(x.maxRH>1.002)throw Fault{8};
    for(int j=0;j<2000 && r.p.total()>stop+1.e-8;j++){
        double dl=step(b,r,eps);
        Meter save=x.product;
        Eq next=draw(b,r,dl,cold,x.product);
        if(next.p.total()<stop){
            double low=0,hi=dl;
            for(int m=0;m<24;m++){
                dl=.5*(low+hi); x.product=save;
                next=draw(b,r,dl,cold,x.product);
                if(next.p.total()>stop)low=dl;
                else hi=dl;
            }
            if(record)x.stream.push_back({x.product.out-save.out,stop});
            r=next; break;
        }
        if(record)x.stream.push_back({x.product.out-save.out,next.p.total()});
        r=next;
    }
    if(std::abs(r.p.total()-stop)>1e-5)throw Fault{9};
    x.end=r;
}
// Carry a requested stopping pressure to the same residual inventory for
// all headers. The gas path is fixed before any downstream work is costed.
inline Release desorb(const Temp& a,const Temp& b,Mol n,double air,double cold,
                      double stop,double eps,bool record){
    Release x;
    double pguess=.04*exp((n.c-1.)/.25);
    Eq r=a.flash(n,{pguess,a.sat*min(.92,n.w/(3.+n.w)),0});
    if(r.p.w>a.sat*1.002)throw Fault{6};
    r=purge(a,r,air,cold,x.purge,eps);
    r=warm(a,r,b,x.product.Q);
    x.hot=r; x.heatup=x.product.Q;
    x.sensible=sens(b.t)-sens(a.t);
    vent(b,r,stop,eps,cold,record,x);
    return x;
}
struct Cycle {
    Roll ad;
    Release el;
    int count=0;
    double err=0;
    double pure()const{return el.product.out.c/(el.product.out.c+el.product.out.i);}
    double recovery()const{return el.product.out.c/ad.fed;}
};
inline Cycle run(const Data& f,int v,const Air& air,const Mode& m,const Rates& k,
                 double high,double pEnd,double pAir,int N,double dt,double eps,
                 double tol=.0005){
    Temp a(f,v,air.t), b(f,v,high);
    double cold=max(Tref,a.t+5.);
    // Start from an illustrative lean state. Only converged cycles are scored.
    double c0=.2, w0=.45;
    const double i0=(a.gas+a.kn)*air.pi;
    Cycle out;
    for(int it=0;it<16;it++){
        Roll u=contact(f,v,air,m,k,c0,w0,N,dt);
        Release x=desorb(a,b,{u.c,u.w,i0},pAir,cold,pEnd,eps,false);
        Mol r=x.end.n;
        double d=max(std::abs(r.c-c0),std::abs(r.w-w0));
        if(d<tol){
            out.ad=u;
            out.el=desorb(a,b,{u.c,u.w,i0},pAir,cold,pEnd,eps,true);
            out.count=it+1; out.err=d;
            return out;
        }
        c0=r.c; w0=r.w;
    }
    throw Fault{10};
}
inline double header(const Release& x,double cold,double p1=0,double p2=0){
    Mol n0{},n1{},n2{};
    for(auto& z:x.stream){
        if(p1>0 && z.p>=p1)n1=n1+z.n;
        else if(p2>0 && z.p>=p2)n2=n2+z.n;
        else n0=n0+z.n;
    }
    double e=n0.c>0?wetWork(n0,x.end.p.total(),cold):0;
    if(n1.c>0)e+=wetWork(n1,p1,cold);
    if(n2.c>0)e+=wetWork(n2,p2,cold);
    return e+x.purge.W;
}
struct Group {double W,high=0,low=0;};
inline Group headers(const Release& x,double cold,bool three){
    double allowed[]={3,5,8,12,18,25,35,50,70,85,atm};
    Group best{header(x,cold)};
    for(double p:allowed)if(p>x.end.p.total()&&p<x.hot.p.total()){
        double w=header(x,cold,p);
        if(w<best.W) best={w,p,0};
        if(three)for(double h:allowed)if(h>p&&h<x.hot.p.total()){
            w=header(x,cold,h,p);
            if(w<best.W)best={w,h,p};
        }
    }
    return best;
}
} // namespace eq
