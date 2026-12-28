#pragma once
// A closed, hot, isothermal cartridge. Gas withdrawn after backward Euler
// relaxation sees the end-of-step pressure and composition. Moles per dry kg.
#include "../amine/lock.hpp"
struct State {
    Mol p,n,solid;
    double binding;
};
State start(const Temp& t,const Eq& x){
    Mol q=x.n-x.p*t.gas;q.i=0;
    return {x.p,x.n,q,x.energy-16*t.kn*x.p.i};
}
// Common relaxation of every site population. The gas space and the swept
// volume are combined in a positive effective-volume equilibrium solve.
struct Draw {
    State next;
    double slope,lambda;
};
Draw at(const Temp& t,const State& s,double a,double l,Mol guess){
    const Mol target=(s.n-s.solid*(1-a))*(1/a);
    Eq g=t.flash(target,guess,(t.gas+l)/a-t.gas);
    Mol p=g.p;
    p.i=s.n.i/(t.gas+t.kn+l);
    Mol n=s.n-p*l;
    Mol q=n-p*t.gas;
    q.i=0.;
    double binding=s.binding*(1-a)+a*(g.energy-16*t.kn*g.p.i);
    double slope=-(g.d*p.c*p.c-2.*g.b*p.c*p.w+g.a*p.w*p.w)/
                 (a*(g.a*g.d-g.b*g.b))-p.i/(t.gas+t.kn+l);
    return {{p,n,q,binding},slope,l};
}
Draw valve(const Temp& t,const State& s,double a,double L,double floor){
    Draw open=at(t,s,a,L,s.p);
    if(open.next.p.total()>=floor)return open;
    Draw shut=at(t,s,a,0.,open.next.p);
    if(shut.next.p.total()<=floor)return shut;
    Draw d=shut;
    double lo=0,hi=L;
    for(int i=0;i<36;i++){
        double z=d.next.p.total()-floor;
        if(std::abs(z)<1e-8)return d;
        if(z>0)lo=d.lambda;else hi=d.lambda;
        double l=d.lambda-z/d.slope;
        if(!(l>lo && l<hi))l=.5*(lo+hi);
        d=at(t,s,a,l,d.next.p);
    }
    throw Fault{31};
}
double pumpvol(Mol x,double p,double T){
    double v=min(psat(T),p*x.w/x.total());
    return (x.c+x.i)*R*T/(p-v);
}
struct Phase {
    double P,seconds;
};
struct Discharge {
    State end{};
    Mol out{},early{};
    double work=0,common=0,q=0,hotMax=0,hotMin=0,pumpMax=0,commonMax=0;
    double pump=0,vol=0,first=0,second=0,maxRH=0,err=0,minHead=1e6,adverse=0;
};
Discharge discharge(const Temp& t,Eq initial,double cold,double duration,
                    double high,double finalP,double switch_s,double k,double speed,
                    double margin,double dt,std::ostream* trace=nullptr,
                    double monitor=-1.){
    State s=start(t,initial);
    Discharge r;
    const double alpha=k*dt/(1.+k*dt);
    const double L=speed*.001*dt/(R*t.t); // volume L/s/kg before throttling
    for(int j=1;j<=int(std::round(duration/dt));++j){
        double seconds=j*dt;
        bool early=seconds<=switch_s+1.e-8;
        double level=early?high:finalP;
        Draw d=valve(t,s,alpha,L,level*(1+margin));
        auto& v=d.next;
        double heat=s.binding-v.binding+16*t.kn*(s.p.i-v.p.i)
                   +(voidM3+t.f.additionalVoid)*(s.p.total()-v.p.total());
        r.q+=heat;
        r.hotMax=max(r.hotMax,heat/dt);
        r.hotMin=min(r.hotMin,heat/dt);
        r.adverse+=max(0.,-heat);
        if(v.p.w>1.002*t.sat)throw Fault{32};
        if(v.p.total()>250.||v.p.c>100.)throw Fault{33};
        r.maxRH=max(r.maxRH,v.p.w/t.sat);
        Mol cut=v.p*d.lambda;
        double vol=0,W=0;
        if(d.lambda>0.){
            r.minHead=min(r.minHead,v.p.total()/level-1.);
            if(v.p.total()+1.e-6<level*(1.+margin))throw Fault{34};
            r.out=r.out+cut;
            if(early)r.early=r.early+cut;
            vol=pumpvol(cut,level,cold);
            double base=pumpvol(cut,finalP,cold);
            r.pump+=vol;r.vol+=base;
            r.pumpMax=max(r.pumpMax,vol/dt);
            r.commonMax=max(r.commonMax,base/dt);
            W=wetWork(cut,level,cold);
            r.work+=W;
            r.common+=wetWork(cut,finalP,cold);
            if(early)r.first+=dt;
            else r.second+=dt;
        }
        if(trace)*trace<<seconds<<','<<level<<','<<v.p.total()<<','<<v.p.c<<','<<v.p.w<<','
            <<v.p.i<<','<<v.n.c<<','<<v.n.w<<','<<cut.c<<','<<cut.w<<','<<cut.i<<','
            <<r.out.c<<','<<r.out.w<<','<<1000.*vol/dt<<','<<1000.*heat/dt<<','<<W<<'\n';
        s=v;
        if(monitor>=0. && std::abs(seconds-.20*duration)<1.e-8 &&
           (monitor<=0. || r.out.c<.50*monitor))switch_s=seconds;
    }
    r.end=s;
    Mol b=initial.n-s.n-r.out;
    r.err=max(std::abs(b.c),max(std::abs(b.w),std::abs(b.i)));
    if(r.err>1e-7)throw Fault{35};
    return r;
}
