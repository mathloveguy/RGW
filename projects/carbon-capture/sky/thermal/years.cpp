// Locked annual transfer with finite heat flux. No numerical-fault forgiveness.
#include "plate.hpp"
#include "../heatpump/electricity.hpp"
#include "../dispatch/meter.hpp"
struct Arm {
    string site;
    int type;
    double rate,U;
    int valve;
    double p1=0.,p2=0.,cap=3.;
    bool bank=false;
};
struct BookHeat {
    int n=0,early=0;
    double rawPeak=0.,warmC=0.,warmW=0.,heatResidual=0.;
    double idleHeat=0,warm=0,hold=0,cool=0,hp=0,vac=0,extra=0,minutes=0;
    double peakH=0,peakV=0,low=1e5,miss=0,holdError=0,peakP=0;
    double rise=0,sensible=0,thermalLag=0,lowStart=1e5;
};
void test(const History& w,Arm x,Design design,double depth){
    Data f("../amine");
    const Card& card=design.c;
    const bool recipe=x.type>0;
    const int v=recipe?0:1;
    Settings fixed=recipe?card.adapt(25.):control[0];
    if(x.p2>0)fixed.end=x.p2;
    Rates k;
    double cap=1.;
    if(recipe){
        cap=card.water;
        f.s={{log(1000./card.half),card.h,card.capacity}};
        f.cap*=cap;k.heatC=card.h;k.kc=.5*card.k;
        fixed.L=depth;fixed.velocity=depth*card.ratio;
    }
#ifdef RETAIN_CARBON
    for(auto& site:f.s)site.q*=RETAIN_CARBON;
#endif
    f.additionalVoid=.002/(476.*fixed.L);
    const Temp init(f,v,fixed.hot+273.15);
    const double initial=recipe?init.state({fixed.end,0.,0.}).n.c:.064;
    double c0=initial,w0=recipe?.02*card.water:.09;
    constexpr int end=8760*slots;
    // The separate early collection panel uses modes 10 through 15.
    const int j=x.valve-10;
    if(j>5 || (j>-8 && j<0))throw std::runtime_error("unknown mode");
    const bool shortTail=j==4||j==5;
    const int lag=(recipe?slots/2:3*slots/4)*(shortTail?5:6)/6;
    const double seconds=recipe?600:900;
    int fault=0,i=0,it=0;
    Book b;
    BookHeat p;
#ifdef ASSEMBLED
    double coldDuty=0.,coldSeconds=0.,coldVolume=0.,coldWorst=0.;
#endif
#ifdef INTERCOOL
    TrainBook pump;
#endif
    StoreBank bank;
    int settled=0;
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
            u=purge(ta,u,1.,cold,purgeBill,.05);
            Device h;
            h.v=v;h.cool=a.t;h.limit=m.hot+273.15;h.source=h.limit+8.;
            h.ua=x.U/10.;h.cap=1.;h.rate=x.rate;
            h.step=3.;h.barrier=20.;h.wall=2.4/(476.*fixed.L);
            double high=recipe?std::sqrt(atm*m.end):18.;
            if(x.p1>0){high=x.p1;m.end=x.p2;}
            double policy=x.valve==2?max(0.,c-c0):-1.;
            // 0 sealed single, 1 sealed split, 2/4 open low, 3/5 open high.
            if(j>=0){
                h.capLine=x.cap/.6; // L/min at 10 g
                if(j>=2)h.warmLine=j%2?high:m.end;
                if(shortTail)h.holdScale=.5;
            }
            StoreBank trial;
            if(x.bank){
                h.cap=x.U<.15?.4:(x.U<.25?.7:1.);
                trial=bank;
                trial.age((i-settled)*stepSeconds);
                h.account=&trial;
            }
#ifdef INTERCOOL
            TrainBook temp=pump;
            h.train=&temp;
#endif
#ifdef ASSEMBLED
#ifdef FOIL_33
#ifdef LIGHT_SKIN
            h.wall*=.25;
#endif
            h.wall+=2710.*.899*.000033/(.002*476.);
#else
            h.wall+=2400.*.00010/(.002*476.);
#endif
            const double coldQ=max(0.,purgeBill.Q);
            const double delay=30.+max(purgeBill.vol/.005,coldQ/h.cap);
            const int lost=static_cast<int>(std::ceil(delay/stepSeconds));
#endif
            Body body=::initial(ta,u);
            auto z=ramp(f,body,h,high,m.end,((j<0 && x.valve)||j==1)?.6*seconds:0.,seconds,cold,nullptr,policy);
            if(z.gas.c<=0.)throw Fault{36};
            int thermal=static_cast<int>(std::ceil(z.seconds/stepSeconds));
#ifdef ASSEMBLED
            thermal+=lost;
#endif
            if(i+thermal>end){b.unrecovered=c-c0;break;}
            if(x.bank){
                trial.age(max(0.,thermal*stepSeconds-z.seconds));
                bank=trial;settled=i+thermal;
            }
#ifdef INTERCOOL
            pump=temp;
#endif
#ifdef ASSEMBLED
            coldSeconds+=lost*stepSeconds;coldDuty+=coldQ;coldVolume+=purgeBill.vol;
            coldWorst=max(coldWorst,lost*double(stepSeconds));
#endif
            p.warmC+=z.warmGas;p.warmW+=z.warmWater;
            p.rawPeak=max(p.rawPeak,z.vaporPeak*600.);
            p.heatResidual=max(p.heatResidual,z.absoluteEnergyError);
            if(z.absoluteEnergyError>1e-3)throw Fault{45};
            p.early+=z.early==.2*seconds;
            p.warm+=z.warm;p.hold+=z.heat;p.cool+=z.rejected;p.hp+=z.hp;
            p.minutes+=seconds/60.;p.thermalLag+=(thermal-lag)*stepSeconds/3600.;
            p.vac+=z.work+purgeBill.W;
            p.peakH=max(p.peakH,z.peakHot*10.);
            p.peakV=max(p.peakV,z.pump*600.);
            p.low=min(p.low,z.dip-273.15);
            p.miss+=z.initial<h.limit-1.;
            p.holdError+=h.limit-z.dip;
            p.lowStart=min(p.lowStart,z.initial-273.15);
            p.peakP=max(p.peakP,z.P);
            p.sensible+=max(0.,sens(z.close)-sens(a.t));
            p.rise+=z.initial-a.t;
            b.c+=z.gas.c;b.w+=z.gas.w;++p.n;
            b.lost+=purgeBill.out.c;out.collect(z.gas);
            c0=z.end.c;w0=z.end.w;
            i+=thermal;
        }
    }catch(Fault e){fault=e.type;}catch(std::runtime_error& e){fault=11;}
    double delta=c0-initial+b.unrecovered;
    double check=b.removed-b.lost-b.c-delta;
    if(!fault && (std::abs(check)>1e-4||i>end))throw std::runtime_error("carbon or clock error");
    double credit=max(0.,out.delivered+min(0.,delta));
    std::cout<<x.site<<','<<x.type<<','<<x.rate<<','<<x.U<<','<<x.valve<<','<<fault<<','<<double(i)/slots
       <<','<<p.n<<','<<p.early<<','<<double(b.pause)/slots<<','<<b.hours
       <<','<<b.air<<','<<b.feed<<','<<b.removed<<','<<b.fan<<','<<b.lost<<','<<b.c<<','<<b.w
       <<','<<delta<<','<<check<<','<<out.dry<<','<<out.rejected<<','<<out.delivered<<','<<credit
       <<','<<p.hold<<','<<p.warm<<','<<p.cool<<','<<p.idleHeat<<','<<p.vac
       <<','<<p.hp<<','<<p.sensible<<','<<p.peakH<<','<<p.peakV<<','<<p.peakP
       <<','<<p.thermalLag<<','<<p.miss<<','<<p.lowStart<<','<<p.low<<','<<p.holdError;
    if(j>=0)std::cout<<','<<p.rawPeak<<','<<p.warmC<<','<<p.warmW<<','<<p.heatResidual;
#ifdef ASSEMBLED
    std::cout<<','<<coldSeconds<<','<<coldDuty<<','<<coldVolume<<','<<coldWorst;
#endif
    if(x.bank){
        bank.age((end-settled)*stepSeconds);
        bank.print(std::cout);
    }
#ifdef INTERCOOL
    pump.print(std::cout);
#endif
    std::cout<<'\n'<<std::flush;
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
    Design d;double mm;
    if(!d.read(std::cin)||!(std::cin>>mm))return 2;
    Arm x;
    std::cout<<std::setprecision(12)<<"site,type,rate,U,valve,fault,last_h,n,short_high,pause,exposure,volume,"
         "feed,removed,fan,purge,C,W,inventory,residual,worst_dry,reject,delivered,credit,hold,warm,cool,"
         "gap_heat,vacuum,hp,sensible,peak_W,peak_Lmin,peak_P,extra_h,miss,start_min,dip_min,deficit_sum"
       <<(argc>2?",raw_Lmin,warm_C,warm_W,max_energy_gap":"");
#ifdef ASSEMBLED
    std::cout<<",cold_seconds,cold_duty,cold_volume,cold_worst";
#endif
    if(argc>4){x.bank=true;StoreBank::header(std::cout);}
#ifdef INTERCOOL
    TrainBook::header(std::cout);
#endif
    std::cout<<'\n';
    while(std::cin>>x.site>>x.type>>x.rate>>x.U>>x.valve){
        if((x.valve>=10)!=(argc>2))return 4;
        if(argc>3 && !(std::cin>>x.p1>>x.p2>>x.cap))return 2;
        if(argc>5&&(!d.read(std::cin)||!(std::cin>>mm)))return 2;
        test(records.at(x.site),x,d,mm*.001);
    }
}
