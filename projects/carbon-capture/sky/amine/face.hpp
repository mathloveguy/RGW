// Air-side implicit balances for a bank of short packed beds.
#pragma once
#include "bed.hpp"
namespace eq {
struct Bulk {double c,w,t;};
#ifndef DAC_INLET_PPM
#define DAC_INLET_PPM 420
#endif
struct Air {
    double t,rh,p,pc,pw,pi;
    Air(double T,double a,double P):t(T),rh(a),p(P){
        pw=a*psat(t); pc=(DAC_INLET_PPM/1000000.)*(p-pw); pi=p-pc-pw;
    }
};
struct Rates {double kc=1,kw=1,heatC=82.,heatW=44.;};
struct Parcel {double pc,pw,t;};
struct Fault {int type;};
inline double cp(double t){return -32300./(t*t)+.00227*t+.994;}
// The gas leaving each volume is at its solid temperature. Rates are
// evaluated at the end of a backward Euler step. F is mol dry carrier/kg.
inline Parcel update(const Data& f,int v,Bulk& u,Parcel a,double p,double F,
                     double dt,const Rates& k,double& peakRh,int& iters){
    const double Fi=F/(p-a.pc-a.pw),ci=Fi*a.pc,wi=Fi*a.pw;
    const double cg=.029*F+.040*ci+.034*wi;
    const double cap=cp(u.t)+.040*u.c+.034*u.w+cg;
    const double base=(u.t+(a.t-u.t)*cg/cap);
    double pc=max(1e-14,a.pc),pw=max(1.e-11,a.pw);
    for(int j=0;j<26;j++){
        ++iters;
        double inv=1./(p-pc-pw), Fo=F*inv;
        double co=Fo*pc,wo=Fo*pw;
        double dc=ci-co, dw=wi-wo;
        double t=base+(k.heatC*dc+k.heatW*dw)/cap;
        if(t<255||t>420)throw Fault{1};
        Temp b(f,v,t);
        if(pw>1.20*b.sat)throw Fault{2};
        Eq g=b.state({pc,pw,0},-b.gas);
        double alpha=dt*.0239*exp(-9.58/(R*t))*k.kc;
        double beta=dt*.0053*k.kw;
        alpha/=1.+alpha; beta/=1.+beta;
        double x=dc-alpha*(g.n.c-u.c),y=dw-beta*(g.n.w-u.w);
        if(std::abs(x)+std::abs(y)<5e-10){
            if(pw>1.002*b.sat)throw Fault{3};
            peakRh=max(peakRh,pw/b.sat);
            u.c+=dc; u.w+=dw; u.t=t;
            return {pc,pw,t};
        }
        double fc=Fo+co*inv,fw=Fo+wo*inv;
        double cross1=co*inv,cross2=wo*inv;
        double tc=(k.heatC*fc+k.heatW*cross2)/cap;
        double tw=(k.heatW*fw+k.heatC*cross1)/cap;
        double xc=alpha*(g.hc-(1.-alpha)*9.58*(g.n.c-u.c))/(R*t*t);
        double xw=beta*g.hw/(R*t*t);
        double a11=fc+alpha*g.a/pc+xc*tc, a12=cross1+alpha*g.b/pw+xc*tw;
        double a21=cross2+beta*g.b/pc+xw*tc, a22=fw+beta*g.d/pw+xw*tw;
        double det=a11*a22-a12*a21;
        double dpc=(a22*x-a12*y)/det,dpw=(a11*y-a21*x)/det;
        double step=max(1.,max(-dpc/(.92*pc),-dpw/(.92*pw)));
        step=max(step,std::abs(dpc*tc+dpw*tw)/10.);
        pc+=dpc/step; pw+=dpw/step;
    }
    throw Fault{4};
}
inline double ergun(const Air& a,double u,double L,double dia=.0006){
    const double mu=1.85e-5*pow(a.t/Tref,.72);
    const double rho=(a.pi*.02897+a.pc*MW+a.pw*.01801528)/(R*a.t);
    double e=.36;
    return L*(150*mu*(1-e)*(1-e)*u/(dia*dia)+1.75*(1-e)*rho*u*u/dia)/(e*e*e);
}
struct Mode {
    double depth=.020,speed=.1,target=.76,late=1.,turn=.52;
    double extra=10.,fan=.70,stop=6*3600.;
};
struct Roll {
    double h=0,c=0,w=0,peak=0,peakRh=0,balance=0,
           balanceW=0,fed=0,W=0,linear=0,quad=0,air=0,frac=0,last=0;
    int steps=0,iters=0;
};
inline Roll contact(const Data& f,int v,const Air& a,const Mode& m,const Rates& k,
                    double c0,double w0,int N,double dt,std::ostream* trace=nullptr){
    std::vector<Bulk> u(N,{c0,w0,a.t});
    Roll r; r.peak=a.t;
    bool slowing=false;
    double initialAdsorb=0,water=0,cbest=-100;
    Roll best;
    for(double time=0;time<m.stop;time+=dt){
        const double vel=m.speed*(slowing?m.late:1.);
        const double kg=476*m.depth;
        const double flow=vel*dt/kg;
        const double F=a.pi*flow/(R*a.t);
        Parcel g{a.pc,a.pw,a.t};
        double c=0,w=0;
        for(auto& s:u){
            g=update(f,v,s,g,a.p,F*N,dt,k,r.peakRh,r.iters);
            r.peak=max(r.peak,s.t);
            c+=s.c; w+=s.w;
        }
        double fi=a.pc*flow/(R*a.t),fo=F*g.pc/(a.p-g.pc-g.pw);
        water+=a.pw*flow/(R*a.t)-F*g.pw/(a.p-g.pc-g.pw);
        initialAdsorb+=fi-fo;
        r.fed+=fi;
        double dwfan=flow/(1000*m.fan);
        double dp=ergun(a,vel,m.depth);
        r.W+=dwfan*(dp+m.extra);
        r.linear+=dwfan*(4*ergun(a,vel/2,m.depth)-dp);
        r.quad+=dwfan*(2*dp-4*ergun(a,vel/2,m.depth));
        r.air+=flow;
        r.h=(time+dt)/3600;
        r.c=c/N; r.w=w/N;
        r.balance=r.c-c0-initialAdsorb;
        r.balanceW=r.w-w0-water;
        r.frac=initialAdsorb/r.fed;
        r.last=1-fo/fi;
        ++r.steps;
        if(trace) *trace<<time+dt<<','<<vel<<','<<r.c<<','<<r.w<<','<<r.peak-273.15
            <<','<<g.t-273.15<<','<<g.pc<<','<<g.pw<<','<<r.last<<','<<r.frac<<','<<r.W<<'\n';
        if(!slowing && r.last<m.turn && time>90.) slowing=true;
        if(r.frac>cbest) cbest=r.frac;
        if(r.frac>=m.target) best=r;
        if(best.steps+1==r.steps && best.steps>0 && r.frac<m.target && time>90. && r.last<m.target-.005){
            double q=best.fed*(best.frac-m.target);
            double s=q/(q+r.fed*(m.target-r.frac));
            for(auto fld:{&Roll::c,&Roll::w,&Roll::fed,&Roll::W,&Roll::air,&Roll::h,
                          &Roll::linear,&Roll::quad,&Roll::balance,&Roll::balanceW}){
                best.*fld+=s*(r.*fld-best.*fld);
            }
            best.frac=m.target;
            break;
        }
        if(time>=1200. && cbest<m.target && r.last<m.target && r.frac>r.last) break;
    }
    if(!best.steps) throw Fault{5};
    return best;
}
} // namespace eq
