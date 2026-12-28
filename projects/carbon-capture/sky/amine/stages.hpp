#pragma once
// Extend the locked air schedules with one optional lower-temperature draw.
// Pressure lines and the final pressure are held fixed throughout.
#include "lock.hpp"
struct Double {
    Release first,last;
    Roll ad;
    int count;
    double err;
    bool split;
    Mol out()const{return first.product.out+last.product.out;}
    double gross()const{return first.product.Q+last.product.Q;}
    double purity()const{Mol n=out();return n.c/(n.c+n.i);}
};
Double cycle2(const Data& f,const Air& a,int v,const Settings& m,double mid,double p1,
              int N=28,double dt=10.,double eps=.05,double tol=.0003,double kc=1.){
    Temp cold(f,v,a.t),h(f,v,m.hot+273.15),b(f,v,mid+273.15);
    double ci=.2,wi=.45,condenser=max(Tref,a.t+5.);
    double inert=(cold.gas+cold.kn)*a.pi;
    Rates k; k.kc=kc;
    for(int i=1;i<=16;i++){
        Roll q=contact(f,v,a,m.mode(),k,ci,wi,N,dt);
        Double r{};
        r.ad=q;
        r.count=i;
        if(p1>0){
            try{
                r.first=desorb(cold,b,{q.c,q.w,inert},2.,condenser,p1,eps,true);
                r.split=true;
            }catch(Fault x){
                if(x.type!=7)throw;
                // Closed intermediate pressure too low. Leave first valve shut.
            }
        }
        if(!r.split){
            r.last=desorb(cold,h,{q.c,q.w,inert},2.,condenser,m.end,eps,true);
        }else{
            Release& z=r.last;
            z.hot=warm(b,r.first.end,h,z.product.Q);
            z.heatup=z.product.Q;
            vent(h,z.hot,m.end,eps,condenser,true,z);
        }
        Mol end=r.last.end.n;
        r.err=max(std::abs(end.c-ci),std::abs(end.w-wi));
        if(r.err<tol)return r;
        ci=end.c;wi=end.w;
    }
    throw Fault{10};
}
// By temperature and pressure group. Do not give the early hold a free inlet.
struct Gas {Mol g{}; double p=0,T=0;};
using Source=std::array<Gas,6>;
Source collect(const Double& x,const Settings& m,double mid, Lines l,int count){
    Source all{};
    for(int j=0;j<2;j++)for(const auto& u:(j?x.last:x.first).stream){
        double level=m.end; int i=0;
        if(count==3 && u.p>=l.low){i=1;level=l.low;}
        if(count==3 && u.p>=l.high){i=2;level=l.high;}
        if(count==2 && u.p>=l.two){i=1;level=l.two;}
        Gas& s=all[3*j+i];
        s.p=level;s.T=j?m.hot:mid;s.g=s.g+u.n;
    }
    return all;
}
inline double work(const Source& s,double cold){
    double sum=0.;
    for(auto& e:s)if(e.p>0)sum+=wetWork(e.g,e.p,cold);
    return sum;
}
inline double hg(Gas e,double C){
    const Mol& m=e.g;
    double s=psat(C+273.15);
    double liq=e.p<=s?0.:max(0.,m.w-(m.i+m.c)*s/(e.p-s));
    return enthalpy(m,C+273.15)-liq*(44.-.0415*(C-25.));
}
struct Ramps {
    double ext=0.,high=0.,pinch=0.,pinchHot=0.;
};
Ramps match(const Data& f,int v,const Double& x, const Source& s,
           double ambient,double mid,double hot,double approach,double coldC){
    Temp h(f,v,hot+273.15),b(f,v,mid+273.15);
    const Release& z=x.last; const Release& y=x.first;
    Eq r=z.hot,e=z.end,init=y.hot;
    Ramps result;
    for(double tick=hot;tick>ambient-1.;tick-=1.){
        const double t=max(tick,ambient);
        Temp rich(f,v,t+273.15);
        Temp lean(f,v,min(hot,t+approach)+273.15);
        e=lean.flash(z.end.n,e.p);
        double source=h.U(z.end)-lean.U(e);
        if(e.p.w>lean.sat*1.002)throw Fault{13};
        for(auto& q:s)if(q.p>0 && q.T>max(coldC,t+approach))
            source+=hg(q,q.T)-hg(q,max(coldC,t+approach));
        double sink=0.;
        if(!x.split||t>mid){
            r=rich.flash(z.hot.n,r.p);
            if(r.p.w>rich.sat*1.002)throw Fault{13};
            sink=z.product.Q-z.heatup+h.U(z.hot)-rich.U(r);
        }else{
            init=rich.flash(y.hot.n,init.p);
            if(init.p.w>rich.sat*1.002)throw Fault{13};
            sink=z.product.Q+y.product.Q-y.heatup+b.U(y.hot)-rich.U(init);
        }
        if(std::abs(t-ambient)<1.e-5 && std::abs(sink-x.gross())>1.e-5)
            throw Fault{14};
        double net=sink-source;
        if(net>result.ext){result.ext=net; result.pinch=t;}
        if(t>=65.){
            // A separate warm utility can satisfy demands through 65 C inclusive.
            // Exclude exactly the hold at 65 C from the duties above 65 C.
            double need=(t==65. && x.split && mid==65.)?z.product.Q-source:net;
            if(need>result.high){result.high=need;result.pinchHot=t;}
        }
    }
    return result;
}
