#pragma once
#include "../relay/unload.hpp"
#include "../target/recipe.hpp"
// Matched differential dry solid recovery. Never borrow heat from desorption.
// All electrical factors multiply kJ of delivered heat to obtain kJ of electricity.
struct Demand {
    double pre=0,recovered=0,hold=0,uniform=0,graded=0,noRec=0;
};
Demand bill(const Data& f,int v,const Temp& lo,const Temp& hi,Eq u,double q,
            double step=4.,double use=.8,double carnot=.5){
    Demand r;
    const double source=lo.t-5.;
    auto inverse=[&](double T){return (1.-source/(T+8.))/carnot;};
    double energy=lo.U(u);
    for(double a=lo.t;a<hi.t-1e-8;){
        double b=min(hi.t,a+step);
        if(a<hi.t-8.-1.e-8)b=min(b,hi.t-8.);
        Temp t(f,v,b);
        u=t.flash(u.n,u.p);
        if(u.p.w>t.sat*1.002)throw Fault{8};
        double de=t.U(u)-energy;
        if(de< -1e-6)throw Fault{37};
        energy=t.U(u);
        double recover=b>hi.t-8.+1.e-7 ? 0. : min(de,use*(sens(b+8.)-sens(a+8.)));
        r.recovered+=recover;
        r.pre+=de;
        r.graded+=inverse(b)*(de-recover);
        a=b;
    }
    r.hold=q;
    r.noRec=(r.pre+q)*inverse(hi.t);
    r.uniform=(r.pre+q-r.recovered)*inverse(hi.t);
    r.graded+=q*inverse(hi.t);
    return r;
}
struct Design {
    int id,shape;
    Card c;
    double fraction;
    bool read(std::istream& in){
        return bool(in>>id>>c.capacity>>c.half>>c.h>>shape>>c.water>>c.k>>c.ratio
            >>c.hot>>c.end>>fraction);
    }
};
struct Annual {
    int n=0;
    double kg=0,p=0,fan=0,lin=0,quad=0,duty=0,unused=0,uniform=0,graded=0,first=0;
    double peak=0,pump=0,error=0,mins=1.,rec=1.,water=0.;
};
struct Period {
    int rounds;
    Roll ads;
    Discharge gas;
    Demand heat;
    double error,purge,residual;
};
Period runOne(const Data& f,const Design& d,const Air& a,bool stress,double timeStep){
    double sky=a.t-273.15;
    const Settings m=d.c.adapt(sky);
    Temp ta(f,0,a.t),th(f,0,m.hot+273.15);
    Mode contactMode=m.mode();contactMode.target=.765;
    Rates k;k.kc=d.c.k*(stress?.5:1.);k.heatC=d.c.h;
    double cold=max(Tref,a.t+5.);
    // Start at the hot carbon equilibrium at the cut pressure as a lean guess.
    double ci=th.state({m.end,0,0}).n.c,wi=.02*d.c.water;
    for(int it=1;it<=18;it++){
        Roll b=contact(f,0,a,contactMode,k,ci,wi,24,10.);
        if(b.h<.25||b.w>=13.75*d.c.water||b.peak>338.15)throw Fault{15};
        Mol rich{b.c,b.w,(ta.gas+ta.kn)*a.pi};
        Eq r=ta.flash(rich,{.04,ta.sat*min(.92,a.rh),0});
        if(r.p.w>ta.sat*1.002)throw Fault{6};
        Meter air;
        Eq u=purge(ta,r,2.,cold,air,.05);
        double q=0;
        Eq h=warm(ta,u,th,q);
        if(h.p.total()>250.||h.p.c>100.||h.p.w>1.002*th.sat)throw Fault{12};
        auto z=discharge(th,h,cold,600.,std::sqrt(atm*m.end),m.end,600.*d.fraction,
                         stress?.003:.01,3.,.05,timeStep);
        double closure=max(std::abs(z.end.n.c-ci),std::abs(z.end.n.w-wi));
        if(closure<.0003){
            if(z.out.c<=0. || z.out.c/(z.out.c+z.out.i)<.995)throw Fault{21};
            if(z.out.c-closure<.745*b.fed)throw Fault{22};
            Demand y=bill(f,0,ta,th,u,z.q+z.adverse);
            if(std::abs(q-y.pre)>1.e-5)throw Fault{37};
            return {it,b,z,y,closure,air.W,b.c-air.out.c-z.out.c-z.end.n.c};
        }
        ci=z.end.n.c;wi=z.end.n.w;
    }
    throw Fault{10};
}
Annual grid(Design d,bool stress,double dt,std::ostream* out=nullptr){
    Data f("../amine");
    f.hill=stress?1:d.shape;
    f.s={{log(1000./d.c.half),d.c.h,d.c.capacity}};
    f.cap*=d.c.water;
    Annual g;
    for(double t:{35.,15.,25.})for(double rh:{.8,.2,.5}){
        Period r=runOne(f,d,Air(t+273.15,rh,100.),stress,dt);
        const auto& a=r.ads;const auto& z=r.gas;const auto& q=r.heat;
        auto m=d.c.adapt(t);
        double n=8760.*.90/(9.*(a.h+.50)),fwh=n/3600.;
        double purity=z.out.c/(z.out.c+z.out.i);
        double recovery=(z.out.c-r.error)/a.fed;
        ++g.n;
        g.kg+=n*z.out.c*MW;
        g.water+=n*z.out.w*.01801528;
        g.p+=(r.purge+z.work)*fwh;
        g.fan+=(a.W-a.linear-a.quad)*fwh;
        g.lin+=a.linear*fwh;
        g.quad+=a.quad*fwh;
        g.duty+=n*(q.pre-q.recovered+q.hold)*1.e-6;
        g.first+=n*q.hold*1.e-6;
        g.unused+=q.noRec*fwh;
        g.uniform+=q.uniform*fwh;
        g.graded+=q.graded*fwh;
        g.mins=min(g.mins,purity);g.rec=min(g.rec,recovery);
        g.peak=max(g.peak,z.hotMax*10.);
        g.pump=max(g.pump,z.pumpMax*600.);
        g.error=max(g.error,std::abs(r.residual));
        if(out)*out<<d.id<<','<<stress<<','<<t<<','<<rh<<','<<r.rounds<<','<<a.h<<','<<a.fed
            <<','<<z.out.c<<','<<z.out.w<<','<<recovery<<','<<purity<<','<<m.hot<<','<<m.end
            <<','<<z.end.n.c<<','<<z.end.n.w<<','<<n<<','<<a.W<<','<<r.purge+z.work
            <<','<<q.pre<<','<<q.hold<<','<<q.recovered<<','<<q.uniform<<','<<q.graded
            <<','<<z.hotMax*10.<<','<<z.pumpMax*600.<<'\n';
    }
    return g;
}
