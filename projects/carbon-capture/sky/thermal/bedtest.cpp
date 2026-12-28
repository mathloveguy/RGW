#include "plate.hpp"
#include "../heatpump/electricity.hpp"
struct Prop {
    int id,type,model;
    double C,RH,rate,UA,W,early,energy,dt,hardware,velocity;
    int warm=0;
    bool track=false;
    double scale=1.,preCap=0.,p1=0.,p2=0.;
};
void test(Prop x,Design d,double depth,std::ostream* tr){
    const bool recipe=x.type>0;
    Data f("../amine");
    Air a(x.C+273.15,x.RH,100.);
    Settings m=recipe?d.c.adapt(x.C):control[0];
    Rates k;
    double low=m.end,high=recipe?std::sqrt(atm*m.end):18.;
    if(x.p1>0){high=x.p1;low=x.p2;}
    int v=x.model;
    double wc=1.;
    if(recipe){
        m.L=depth;m.velocity=depth*d.c.ratio;
        f.s={{log(1000./d.c.half),d.c.h,d.c.capacity}};
        f.cap*=d.c.water;wc=d.c.water;
        k.heatC=d.c.h;k.kc=d.c.k*.5;
    }
    f.additionalVoid=x.hardware*.002/(476.*m.L);
    Device h;
    h.v=v;h.cool=a.t;h.limit=m.hot+273.15;h.source=h.limit+8.;
    h.ua=x.UA/10.;h.cap=x.W/10.;h.rate=x.rate;
    h.step=x.dt;h.barrier=x.energy;h.wall=x.hardware*2.4/(476.*m.L);
    h.speed=x.velocity;
    h.capLine=x.preCap/.6; // L/min on 10 g to L/(s kg)
    h.holdScale=x.scale;
    h.warmLine=x.warm==1?low:(x.warm==2?high:0.);
    double duration=recipe?600.:900.;
    Temp ta(f,v,a.t),th(f,v,h.limit);
    double ci=recipe?th.state({low,0.,0.}).n.c:.064;
    double wi=recipe?.02*d.c.water:.09;
    double cond=max(Tref,a.t+5.);
    Mode air=m.mode();
    if(recipe)air.target=.765;
    for(int j=1;j<=24;++j){
        Roll b=contact(f,v,a,air,k,ci,wi,28,10.);
        if(b.h<.25||b.w>=13.75*wc||b.peak>338.15)throw Fault{15};
        Eq q=ta.flash({b.c,b.w,(ta.gas+ta.kn)*a.pi},{.04,ta.sat*min(.92,x.RH),0.});
        if(q.p.w>1.002*ta.sat)throw Fault{6};
        Meter bleed;
        q=purge(ta,q,x.hardware?1.:2.,cond,bleed,.05);
        Body u=initial(ta,q);
        StoreBank account;
        if(x.track)h.account=&account;
        auto z=ramp(f,u,h,high,low,x.early*duration,duration,cond);
        double err=max(std::abs(ci-z.end.c),std::abs(wi-z.end.w));
        ci=z.end.c;wi=z.end.w;
        if(z.gas.c<=1.e-9)throw Fault{36};
        if(err>=.0003)continue;
        h.account=nullptr;
        if(tr)ramp(f,u,h,high,low,x.early*duration,duration,cond,tr);
        auto tC=[](double T){return T-273.15;};
        std::cout<<"0,"<<j<<','<<err<<','<<b.h<<','<<b.fed<<','<<b.W<<','
           <<bleed.out.c<<','<<bleed.W<<','<<z.seconds<<','<<z.warm<<','<<z.heat<<','<<z.rejected
           <<','<<z.work<<','<<z.common<<','<<z.hp<<','<<z.gas.c<<','<<z.gas.w<<','<<z.gas.i
           <<','<<z.earlyC<<','<<ci<<','<<wi<<','<<z.high<<','<<z.P<<','<<tC(z.initial)<<','
           <<tC(z.dip)<<','<<tC(z.close)<<','<<tC(z.cool)<<','<<z.peak*10.<<','<<z.peakHot*10.
           <<','<<z.pump*600.<<','<<z.volume*10.<<','<<z.err<<','<<z.rh<<','<<sens(h.limit)-sens(a.t)
           <<','<<m.L<<','<<m.hot<<','<<z.absoluteEnergyError;
        if(x.preCap>0)std::cout<<','<<x.warm<<','<<x.scale<<','<<x.preCap
            <<','<<z.warmGas<<','<<z.warmWater<<','<<z.vaporPeak*600.;
        if(x.track)std::cout<<','<<d.id<<','<<account.s[1].base;
        return;
    }
    throw Fault{10};
}
int main(int argc,char**argv){
    Design d;
    double mm;
    if(!d.read(std::cin)||!(std::cin>>mm))return 2;
    Prop x;
    bool extended=argc>2;
    x.track=argc>4;
    std::cout<<std::setprecision(11)<<"id,type,model,C,RH,rate,UA,W,early,activation,dt,extra,speed,"
        "fault,cycles,error,air_h,feed,fan,loss,purgeW,seconds,warm,hold,reject,work,common,hp,C_out,W_out,I_out,"
        "C_early,C_left,W_left,start_P,max_P,begin_C,dip_C,final_C,cool_C,peak_W,peak_hold_W,peak_Lmin,volume_L,"
        "residual,rh_max,sensible,L_m,hot_C,check_kJ_kg"
       <<(extended?",warmMode,scale,preCap,early_C,early_W,pre_peak_Lmin":"")<<(x.track?",recipe,track06":"")<<'\n';
    while(std::cin>>x.id>>x.type>>x.model>>x.C>>x.RH>>x.rate>>x.UA>>x.W>>x.early
          >>x.energy>>x.dt>>x.hardware>>x.velocity){
        if(extended && !(std::cin>>x.warm>>x.scale>>x.preCap))return 2;
        if(argc>3 && !(std::cin>>x.p1>>x.p2))return 2;
        if(x.track&&(!d.read(std::cin)||!(std::cin>>mm)))return 2;
        std::cout<<x.id<<','<<x.type<<','<<x.model<<','<<x.C<<','<<x.RH<<','<<x.rate<<','<<x.UA
             <<','<<x.W<<','<<x.early<<','<<x.energy<<','<<x.dt<<','<<x.hardware<<','<<x.velocity<<',';
        try{
            std::ofstream tr;
            if(argc>1&&std::string(argv[1])!="-"){
                tr.open(std::string(argv[1])+"/time"+std::to_string(x.id)+".csv");
                tr<<std::setprecision(9)<<"phase,time_s,level_kPa,T_C,total_kPa,pC,pW,pI,W_10g,Lmin_10g,C_left,W_left,C_released,W_released\n";
            }
            test(x,d,mm*.001,tr.is_open()?&tr:nullptr);
        }catch(Fault e){std::cout<<e.type;}catch(std::runtime_error& e){std::cout<<11;}
        std::cout<<'\n'<<std::flush;
    }
}
