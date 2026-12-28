#include "unload.hpp"
#include "../target/recipe.hpp"
struct Input {
    int id,type;
    double temp,rh,kinetics,speed,early_s,margin,dt,scale;
};
struct Record {
    int runs=0;
    Roll ad{};
    Meter purge{};
    double warm=0.,sens=0.,initial=0.,error=0.;
    Discharge discharge{};
};
Record simulate(Input x,Card c,const Lines* lines,std::ostream* trace=nullptr){
    Data f("../amine");
    const bool recipe=x.type>0;
    const Air a(x.temp+273.15,x.rh,100.);
    const int variant=recipe?0:1;
    const Settings m=recipe?c.adapt(x.temp):control[-x.type-1];
    const double cold=max(Tref,a.t+5.);
    const double duration=(recipe?600.:900.)*x.scale;
    const double high=recipe?std::sqrt(atm*m.end):lines[-x.type-1].two;
    Rates k;
    if(recipe){
        f.s={{log(1000./c.half),c.h,c.capacity}};
        f.cap*=c.water*(x.type==2?4.:1.);
        k.kc=c.k*.5;k.heatC=c.h;
    }
    Temp ta(f,variant,a.t),th(f,variant,m.hot+273.15);
    Mol lean{recipe?.75715:(x.type==-1?.064:.23),recipe?1.e-7:(x.type==-1?.09:.41),0.};
    Record r;
    for(int rep=1;rep<=24;++rep){
        Roll air=contact(f,variant,a,m.mode(),k,lean.c,lean.w,28,10.);
        if(air.h<.25||air.peak>338.15||air.w>=13.75)throw Fault{15};
        Mol n{air.c,air.w,(ta.gas+ta.kn)*a.pi};
        Eq init=ta.flash(n,{.04*exp((n.c-1.)/.25),ta.sat*min(.92,n.w/(3.+n.w)),0});
        if(init.p.w>ta.sat*1.002)throw Fault{6};
        Meter purgeBill;
        Eq coldPurged=purge(ta,init,2.,cold,purgeBill,.05);
        double heat=0.;
        Eq hot=warm(ta,coldPurged,th,heat);
        if(hot.p.total()>250.||hot.p.c>100.||hot.p.w>1.002*th.sat)throw Fault{12};
        auto dischargeOnce=[&](std::ostream* sink){
            return discharge(th,hot,cold,duration,high,m.end,x.early_s,x.kinetics,
                             x.speed,x.margin,x.dt,sink);
        };
        Discharge z=dischargeOnce(nullptr);
        if(z.out.c<=0.)throw Fault{36};
        double diff=max(std::abs(z.end.n.c-lean.c),std::abs(z.end.n.w-lean.w));
        r={rep,air,purgeBill,heat,sens(th.t)-sens(ta.t),hot.p.total(),diff,z};
        if(diff<.0003){
            if(trace)dischargeOnce(trace);
            return r;
        }
        lean=z.end.n;
    }
    throw Fault{10};
}
int main(int argc,char** argv){
    auto l=settings("../amine/settings.csv");
    Card c;
    if(!(std::cin>>c.capacity>>c.half>>c.h>>c.water>>c.k>>c.ratio>>c.hot>>c.end))return 1;
    std::cout<<std::setprecision(11)
       <<"id,type,T,RH,k,speed,early_s,margin,dt,scale,fault,cycles,error,air_h,air_m3,feed,fan_kJ,peak_C,air_loss,purge_kJ,warm_kJ,sensible_kJ,initial_kPa,product,water,inert,early_C,early_W,final_kPa,final_C,final_W,ideal_one,ideal_two,pump_m3,split_m3,peak_one_Lps,peak_two_Lps,Q_kJ,peak_Wkg,negative_kJ,first_s,second_s,margin_min,closure\n";
    Input x;
    while(std::cin>>x.id>>x.type>>x.temp>>x.rh>>x.kinetics>>x.speed>>x.early_s>>x.margin>>x.dt>>x.scale){
        std::cout<<x.id<<','<<x.type<<','<<x.temp<<','<<x.rh<<','<<x.kinetics<<','<<x.speed<<','
            <<x.early_s<<','<<x.margin<<','<<x.dt<<','<<x.scale<<',';
        try{
            std::ofstream log;
            if(argc>1){
                log.open(std::string(argv[1])+"/release"+std::to_string(x.id)+".csv");
                log<<std::setprecision(10)<<"s,level_kPa,total_kPa,pC,pW,pI,C_left,W_left,dC,dW,dI,C_out,W_out,Lps_kg,W_kg,ideal_kJ\n";
            }
            auto y=simulate(x,c,l.data(),argc>1?&log:nullptr);
            auto& a=y.ad;auto& z=y.discharge;
            std::cout<<"0,"<<y.runs<<','<<y.error<<','<<a.h<<','<<a.air<<','<<a.fed<<','<<a.W<<','
               <<a.peak-273.15<<','<<y.purge.out.c<<','<<y.purge.W<<','<<y.warm<<','<<y.sens<<','
               <<y.initial<<','<<z.out.c<<','<<z.out.w<<','<<z.out.i<<','<<z.early.c<<','<<z.early.w
               <<','<<z.end.p.total()<<','<<z.end.n.c<<','<<z.end.n.w<<','<<z.common<<','<<z.work
               <<','<<z.vol<<','<<z.pump<<','<<z.commonMax*1000<<','<<z.pumpMax*1000<<','<<z.q
               <<','<<z.hotMax*1000<<','<<z.adverse<<','<<z.first<<','<<z.second<<','<<z.minHead<<','<<z.err;
        }catch(Fault e){std::cout<<e.type;}catch(std::runtime_error& e){std::cout<<11;}
        std::cout<<'\n'<<std::flush;
    }
}
