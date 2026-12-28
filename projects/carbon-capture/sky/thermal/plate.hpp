#pragma once
// Finite heat delivery during sealed heating, valve discharge and closed cooling.
// Temperature, composition, relaxation, valve pressure and energy solved together.
#include "../relay/unload.hpp"
#include "../early/cap.hpp"
#include "../bank/store.hpp"
#ifdef INTERCOOL
#include "../manifold/stages.hpp"
#endif
struct Body {
    State x;
    double t,L,airH,first;
};
double layer1(const Temp& b,double w){
    return b.f.cap*b.b1*w/(1.-b.l2*w+b.b1*w);
}
Body initial(const Temp& b,Eq r){
    return {start(b,r),b.t,b.L,16*b.kn*r.p.i,layer1(b,r.p.w)};
}
struct Device {
    int v=1;
    double source=391.15,limit=383.15,cool=298.15;
    double ua=.03;  // kW/(K kg), multiply by 10 for W/K at 10 g
    double cap=1.;  // kW/kg
    double wall=0.; // dead heat capacity, kJ/(kg dry K)
    double rate=.010,barrier=20.;
    double step=3.,speed=3.,margin=.05;
    // Optional warm extraction and capacity constraint. Defaults are sealed.
    double warmLine=0.,capLine=0.,holdScale=1.,minGasT=0.;
    StoreBank* account=nullptr;
#ifdef INTERCOOL
    TrainBook* train=nullptr;
#endif
};
struct Tick {
    Body body;
    Mol cut;
    double heat,off;
};
struct Evolution {
    const Data& f;
    const Body& a;
    const Device& m;
    double level;
    bool cooling;
    Tick calculate(double T)const{
        Temp b(f,m.v,T);
        double step=m.step;
        double k=m.rate*exp(m.barrier/R*(1./m.limit-1./T));
        double z=k*step/(1.+k*step);
        State shifted=a.x;
        shifted.binding+=(b.L-a.L)*(a.x.solid.w-a.first);
        double maxL=m.speed*.001*step/(R*T);
        Draw d=level>0 ? valve(b,shifted,z,maxL,(1.+m.margin)*level)
                       : at(b,shifted,z,0.,shifted.p);
        if(level>0. && m.capLine>0.){
            double cap=m.capLine*.001*step*level/(R*max(T,m.minGasT));
            d=choke(b,shifted,z,d,cap);
        }
        State r=d.next;
        Mol cut=r.p*d.lambda;
        double air=16*b.kn*r.p.i;
        double first=(1-z)*a.first+z*layer1(b,r.p.w);
        const Mol& old=a.x.n;
        double cp=m.wall+.040*old.c+.034*old.w+.029*old.i;
        double need=sens(T)-sens(a.t)+cp*(T-a.t)+a.x.binding-r.binding+a.airH-air
                    +(voidM3+f.additionalVoid)*(a.x.p.total()-r.p.total());
        double flow=cooling?-m.ua*max(0.,T-m.cool):min(m.cap,m.ua*max(0.,m.source-T));
        return {{r,T,b.L,air,first},cut,need,need-flow*step};
    }
    Tick solve()const{
        // Solve the heat balance. At the set point allow the heater to turn down
        // to any nonnegative duty. Cooling never borrows forced refrigeration.
        bool pinned=!cooling;
        double T0=a.t;
        Tick r=calculate(T0);
        if(pinned && T0==m.limit && r.off<=0. && r.heat>=0.){r.off=0.;return r;}
        double lo=min(T0-25.,m.cool),hi=pinned?m.limit:T0+15.;
        if(!cooling && r.off>0. && T0>=hi-1.e-8 && r.heat<0.)throw Fault{41};
        double prevX=T0,prevY=r.off;
        if(prevY>0)hi=T0;else lo=T0;
        double deriv=cp(T0)+m.wall+.04*a.x.n.c+.034*a.x.n.w+(cooling?m.ua*m.step:0.);
        for(int j=0;j<44;j++){
            if(std::abs(r.off)<1.e-8)return r;
            double next=j<12?prevX-prevY/deriv:.5*(hi+lo);
            if(pinned && next>=m.limit && hi==m.limit){
                next=hi;
            }else if(!(next>lo&&next<hi))next=.5*(hi+lo);
            r=calculate(next);
            if(pinned && next==m.limit && r.off<=0.){
                if(r.heat< -1.e-7)throw Fault{41};
                r.off=0.;
                return r;
            }
            double slope=(r.off-prevY)/(next-prevX);
            if(r.off>0.)hi=next;else lo=next;
            if(std::isfinite(slope)&&slope>.1)deriv=slope;
            prevX=next;prevY=r.off;
        }
        if(std::abs(r.off)>2.e-6)throw Fault{42};
        return r;
    }
};
struct Result {
    double top=0,initial=0,P=0,high=0,earlyC=0,dip=1.e6,close=0,cool=0;
    double warm=0,heat=0,rejected=0,work=0,common=0,hp=0,peak=0,pump=0,volume=0;
    double warmGas=0.,warmWater=0.,vaporPeak=0.;
    double absoluteEnergyError=0,err=0,rh=0,peakHot=0,firstEnd=0,seconds=0,early=0;
    Mol gas{},end{};
};
Result ramp(const Data& f,Body a,Device m,double high,double low,double early,
           double duration,double cond,std::ostream* tr=nullptr,double monitor=-1.){
    Result r;
    Mol n=a.x.n;
    auto energy=[&](Body z){
        const auto& b=z.x;
        return sens(z.t)+m.wall*(z.t-Tref)+enthalpy(b.n,z.t)-b.binding
               -z.airH-(voidM3+f.additionalVoid)*b.p.total();
    };
    double startU=energy(a),enthalpyOut=0.,external=0.;
    m.minGasT=cond;
    for(int phase=0;phase<3;++phase){
        int maxCount=std::lround(duration*(phase==2?4.:(phase==1?m.holdScale:1.))/m.step);
        for(int j=1;j<=maxCount;j++){
            double s=j*m.step;
            bool on=phase==1;
            double line=on?(s<=early?high:low):(phase==0?m.warmLine:0.);
            Evolution system{f,a,m,line,phase==2};
            Tick t=system.solve();
            a=t.body;
            Mol q=a.x.p;
            enthalpyOut+=enthalpy(t.cut,a.t);
            double full=(phase==2?-m.ua*max(0.,a.t-m.cool):
                         min(m.cap,m.ua*max(0.,m.source-a.t)))*m.step;
            if(phase!=2 && a.t==m.limit)
                full=std::clamp(t.heat,0.,full);
            external+=full;
            if(m.account)m.account->add(a.t,m.cool,full,m.step);
            double P=q.total();
            if(P>250.||q.c>100.)throw Fault{33};
            r.rh=max(r.rh,q.w/psat(a.t));
            if(r.rh>1.002)throw Fault{32};
            r.P=max(r.P,P);
            r.err=max(r.err,std::abs(t.off));
            r.peak=max(r.peak,t.heat/m.step);
            r.top=max(r.top,a.t);
            r.seconds+=m.step;
            if(phase==0)r.warm+=t.heat;
            if(phase==2)r.rejected-=t.heat;
            double actual=0.;
            if(on){
                r.peakHot=max(r.peakHot,t.heat/m.step);
                r.heat+=t.heat;
                r.dip=min(r.dip,a.t);
            }
            if(line>0.){
                r.gas=r.gas+t.cut;
                if(phase==0){r.warmGas+=t.cut.c;r.warmWater+=t.cut.w;}
                if(line==high){r.earlyC+=t.cut.c;r.firstEnd=a.t;}
                if(t.cut.total()>0.){
                    r.work+=wetWork(t.cut,line,cond);
#ifdef INTERCOOL
                    if(m.train)m.train->add(t.cut,line,high,cond,m.step,high==low);
#endif
                    r.common+=wetWork(t.cut,low,cond);
                    actual=pumpvol(t.cut,line,cond);
                    r.pump=max(r.pump,actual/m.step);
                    r.volume+=actual;
                    double rawFlow=t.cut.total()*R*max(a.t,cond)/line/m.step;
                    r.vaporPeak=max(r.vaporPeak,rawFlow);
                    if(m.capLine>0. && rawFlow>m.capLine*.001+1e-8)throw Fault{48};
                    if(P+1.e-6<line*(1.+m.margin))throw Fault{34};
                }
            }
            if(phase!=2)r.hp+=max(0.,t.heat)*(1.-(m.cool-5.)/m.source)/.50;
            if(tr)*tr<<phase<<','<<r.seconds<<','<<line<<','<<a.t-273.15<<','<<P<<','<<q.c<<','
                     <<q.w<<','<<q.i<<','<<t.heat*10./m.step<<','<<actual*600./m.step<<','
                     <<a.x.n.c<<','<<a.x.n.w<<','<<r.gas.c<<','<<r.gas.w<<'\n';
            if(phase==1 && s==.20*duration && monitor>=0. &&
               (monitor==0.||r.gas.c<.50*monitor))early=s;
            if(phase==2 && s>=duration && a.t<=m.cool+2.)break;
        }
        if(phase==0){r.initial=a.t;r.high=a.x.p.total();}
        if(phase==1)r.close=a.t;
    }
    r.end=a.x.n;r.cool=a.t;r.early=early;
    if(r.cool>m.cool+2.00001)throw Fault{44};
    r.absoluteEnergyError=std::abs(energy(a)-startU+enthalpyOut-external);
    if(tr && r.absoluteEnergyError>1.e-3)throw Fault{45};
    Mol b=n-r.end-r.gas;
    if(max(std::abs(b.c),max(std::abs(b.i),std::abs(b.w)))>1e-7)throw Fault{35};
    return r;
}
