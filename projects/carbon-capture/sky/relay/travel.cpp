// Integrated one-year test at fixed control settings. See HOLDOUT.md.
#include "unload.hpp"
#include "../target/recipe.hpp"
#include "../dispatch/meter.hpp"
struct Arm {
    string site;
    int type;
    double rate;
    int valve;
};
struct Ledger {
    int n=0,shortened=0,lower=0;
    double peak=0,peakCool=0,peakOne=0,peakHeat=0;
    double suction=0,refVol=0,hold=0,preheat=0,sensible=0,idleHeat=0;
    double single=0,split=0,cold=0,CO2=0,H2O=0;
};
void test(const History& w,Arm x,Card card){
    Data f("../amine");
    const bool recipe=x.type>0;
    const int v=recipe?0:1;
    Settings fixed=recipe?card.adapt(25.):control[0];
    Rates k;
    double cap=1.;
    if(recipe){
        cap=card.water*(x.type==2?4.:1.);
        f.s={{log(1000./card.half),card.h,card.capacity}};
        f.cap*=cap;k.heatC=card.h;k.kc=.5*card.k;
    }
    double c0=recipe?.75715:.064,w0=recipe?1e-7:.09;
    const double initial=c0;
    constexpr int end=8760*slots;
    const int lag=recipe?slots/2:3*slots/4;
    const double seconds=recipe?600:900;
    int fault=0,i=0,it=0;
    Book b;
    Ledger p;
    Receiver out(1);
    try{
        while(i+lag<end){
            if(!w[i/slots].eligible(false)){
                int j=(1+i/slots)*slots;
                b.weatherIdle+=j-i;i=j;continue;
            }
            std::array<Bulk,nz> bed;
            for(auto& q:bed)q={c0,w0,w[i/slots].c+273.15};
            b.starts++;
            Monitor monitor(0,.765,0.);
            bool finish=false,park=false;
            while(i+lag<end){
                const Hour& hour=w[i/slots];
                if(!hour.eligible(false)){
                    int j=(1+i/slots)*slots;
                    b.pause+=j-i;i=j;park=true;continue;
                }
                Air a=hour.air();
                if(park){
                    for(auto& u:bed){
                        if(a.t>u.t)p.idleHeat+=(sens(a.t)-sens(u.t)+
                               (.040*u.c+.034*u.w)*(a.t-u.t))/nz;
                        u.t=a.t;
                    }
                    park=false;
                }
                double vol=fixed.velocity*stepSeconds/(476.*fixed.L);
                double F=a.pi*vol/(R*a.t),cin=a.pc*vol/(R*a.t);
                Parcel g{a.pc,a.pw,a.t};
                for(auto& u:bed){
                    g=update(f,v,u,g,a.p,F*nz,stepSeconds,k,b.wet,it);
                    b.peak=max(b.peak,u.t);
                }
                double gain=cin-F*g.pc/(a.p-g.pc-g.pw);
                b.air+=vol;b.feed+=cin;b.removed+=gain;
                b.fan+=vol*(ergun(a,fixed.velocity,fixed.L)+10.)/700.;
                ++i;b.hours+=1./slots;
                if(monitor.observe(cin,gain)){finish=true;break;}
            }
            double c=0,r=0;
            for(auto& q:bed){c+=q.c;r+=q.w;}
            c/=nz;r/=nz;
            if(!finish){b.unrecovered=c-c0;break;}
            if(r>=13.75*cap||b.peak>338.15)throw Fault{15};
            const Hour& last=w[(i-1)/slots];
            Air a=last.air();
            double cold=max(Tref,a.t+5.);
            Settings m=recipe?card.adapt(last.c):fixed;
            Temp ta(f,v,a.t);
            Mol loaded{c,r,a.pi*(ta.gas+ta.kn)};
            Eq u=ta.flash(loaded,{.04*exp((c-1.)/.25),ta.sat*min(.92,r/(3.+r)),0.});
            if(u.p.w>1.002*ta.sat)throw Fault{6};
            Meter purgeBill;
            u=purge(ta,u,2.,cold,purgeBill,.05);
            Eq h;
            double warmQ=0;
            double T=m.hot;
            for(;;){
                Temp trial(f,v,T+273.15);
                warmQ=0;
                h=warm(ta,u,trial,warmQ);
                if(h.p.w>1.002*trial.sat)throw Fault{8};
                if(h.p.total()<=250. && h.p.c<=100.)break;
                if(T<=70.)throw Fault{12};
                T=max(70.,T-2.);
            }
            p.lower+=(T<m.hot);
            Temp th(f,v,T+273.15);
            double high=recipe?std::sqrt(atm*m.end):18.;
            double policy=x.valve==2?max(0.,c-c0):-1.;
            auto z=discharge(th,h,cold,seconds,high,m.end,x.valve?.6*seconds:0.,
                             x.rate,3.,.05,1.,nullptr,policy);
            if(z.out.c<=0)throw Fault{36};
            if(x.valve==2 && policy>0 && z.first<=.2*seconds)++p.shortened;
            double sensible=sens(th.t)-sens(ta.t);
            if(warmQ+z.q<sensible)throw Fault{16};
            p.hold+=z.q+z.adverse;p.preheat+=warmQ;p.sensible+=sensible;
            p.peakHeat=max(p.peakHeat,z.hotMax);p.peak=max(p.peak,warmQ/seconds);
            p.peakCool=max(p.peakCool,z.pumpMax);p.peakOne=max(p.peakOne,z.commonMax);
            p.single+=z.common;p.split+=z.work;p.cold+=purgeBill.W;
            p.suction+=z.pump;p.refVol+=z.vol;
            p.CO2+=z.out.c;p.H2O+=z.out.w;++p.n;
            b.lost+=purgeBill.out.c;out.collect(z.out);
            c0=z.end.n.c;w0=z.end.n.w;
            i+=lag;
        }
    }catch(Fault e){fault=e.type;}catch(std::runtime_error& e){fault=11;}
    double delta=c0-initial+b.unrecovered;
    double check=b.removed-b.lost-p.CO2-delta;
    if(!fault && (std::abs(check)>1e-4||i>end))throw std::runtime_error("carbon or clock error");
    double credit=max(0.,out.delivered+min(0.,delta));
    std::cout<<x.site<<','<<x.type<<','<<x.rate<<','<<x.valve<<','<<fault<<','<<double(i)/slots
       <<','<<p.n<<','<<p.lower<<','<<p.shortened<<','<<double(b.pause)/slots<<','<<b.hours
       <<','<<b.air<<','<<b.feed<<','<<b.removed<<','<<b.fan<<','<<b.lost<<','<<p.CO2<<','<<p.H2O
       <<','<<delta<<','<<check<<','<<out.dry<<','<<out.rejected<<','<<out.delivered<<','<<credit
       <<','<<p.hold<<','<<p.preheat<<','<<p.sensible<<','<<p.idleHeat<<','<<p.cold
       <<','<<p.single<<','<<p.split<<','<<p.suction<<','<<p.refVol<<','<<p.peakHeat*10
       <<','<<p.peak*10<<','<<p.peakCool*600<<','<<p.peakOne*600<<'\n'<<std::flush;
}
int main(int argc,char**argv){
    std::map<string,History> records;
    std::ifstream in(argv[1]);
    std::string line;std::getline(in,line);
    int count=0;
    for(;std::getline(in,line);++count){
        std::replace(line.begin(),line.end(),',',' ');
        std::istringstream s(line);
        int id;string tag;Hour h;
        if(!(s>>tag>>id>>h.c>>h.a>>h.p))return 2;
        records[tag].at(id)=h;
    }
    if(count!=8760*8)return 3;
    Card c;
    if(!(std::cin>>c.capacity>>c.half>>c.h>>c.water>>c.k>>c.ratio>>c.hot>>c.end))return 1;
    std::cout<<std::setprecision(12)<<"site,type,rate,valve,fault,last_h,n,cooler,short_high,pause,exposure,volume,"
         "feed,removed,fan,purge,C,W,inventory,residual,worst_dry,reject,delivered,credit,hold,warm,sensible,"
         "gap_heat,cold,single,split,suction,ref_suction,peak_W_10g,preheat_W_10g,peak_Lmin_10g,ref_Lmin_10g\n";
    Arm x;
    while(std::cin>>x.site>>x.type>>x.rate>>x.valve)test(records.at(x.site),x,c);
}
