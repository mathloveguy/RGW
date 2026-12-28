// Outdoor electric operation with and without header volume and heated hardware.
#include "electricity.hpp"
#include "../dispatch/meter.hpp"
struct Case {
    string site;
    int stress,hardware;
    double Lmm;
    Design d;
    bool read(std::istream& s){
        return (s>>site>>stress>>hardware>>Lmm) && d.read(s);
    }
};
struct Year {
    int n=0,lower=0;
    double hotMax=0,warmMax=0,peakVol=0,release=0,extra=0,idleHeat=0,suction=0;
    double hold=0,warm=0,recovered=0,uniform=0,graded=0,raw=0;
};
inline double elec_factor(double top,double air){return (1.-(air-5.)/(top+8.))/.5;}
void simulate(const History& w,Case x,std::ostream* log=nullptr){
    Data f("../amine");
    const Design& d=x.d;
    const Card& card=d.c;
    const double L=x.Lmm*.001,vel=card.ratio*L;
    const double heatCap=x.hardware?2.4/(476.*L):0.;
    f.additionalVoid=x.hardware?.002/(476.*L):0.;
    f.hill=x.stress?1:d.shape;
    f.s={{std::log(1000./card.half),card.h,card.capacity}};
    f.cap*=card.water;
    const double charge=x.hardware==2?1.:2.;
    const double rate=x.stress?.003:.01;
    Rates k;
    k.kc=card.k*(x.stress?.5:1.);k.heatC=card.h;
    const Temp init(f,0,card.hot+273.15);
    const double initial=init.state({card.end,0.,0.}).n.c;
    double c0=initial,w0=.02*card.water;
    int fault=0,i=0,it=0;
    const int end=(log?8784:8760)*slots,lag=slots/2;
    const int v=0;
    const double cap=card.water;
    Book b;
    Year p;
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
            std::map<int,double> grid;
            const double startFeed=b.feed,startIdle=p.idleHeat;
            const int started=i;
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
                double vol=vel*stepSeconds/(476.*L);
                double F=a.pi*vol/(R*a.t),cin=a.pc*vol/(R*a.t);
                Parcel g{a.pc,a.pw,a.t};
                for(auto& u:bed){
                    g=update(f,v,u,g,a.p,F*nz,stepSeconds,k,b.wet,it);
                    b.peak=max(b.peak,u.t);
                }
                double gain=cin-F*g.pc/(a.p-g.pc-g.pw);
                b.air+=vol;b.feed+=cin;b.removed+=gain;
                const double work=vol*(ergun(a,vel,L)+10.)/700.;
                b.fan+=work;
                if(log)grid[i/slots]+=work;
                ++i;b.hours+=1./slots;
                if(monitor.observe(cin,gain)){finish=true;break;}
            }
            double c=0,r=0;
            for(auto& q:bed){c+=q.c;r+=q.w;}
            c/=nz;r/=nz;
            if(!finish){
                if(log)grid[std::min(8783,i/slots)]+=p.idleHeat-startIdle;
                if(log)for(auto [h,wk]:grid)
                    *log<<d.id<<','<<x.stress<<','<<x.hardware<<','<<p.n<<','<<h<<','
                        <<wk<<','<<b.feed-startFeed<<','<<c-c0<<",0,0,0,"<<started<<','<<i<<",0,0,0\n";
                b.unrecovered=c-c0;break;
            }
            if(r>=13.75*cap||b.peak>338.15)throw Fault{15};
            const Hour& last=w[(i-1)/slots];
            Air a=last.air();
            double cold=max(Tref,a.t+5.);
            Settings m=card.adapt(last.c);
            Temp ta(f,v,a.t);
            Mol loaded{c,r,a.pi*(ta.gas+ta.kn)};
            Eq u=ta.flash(loaded,{.04*exp((c-1.)/.25),ta.sat*min(.92,r/(3.+r)),0.});
            if(u.p.w>1.002*ta.sat)throw Fault{6};
            Meter purgeBill;
            u=purge(ta,u,charge,cold,purgeBill,.05);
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
            auto z=discharge(th,h,cold,600.,std::sqrt(atm*m.end),m.end,d.fraction*600.,
                             rate,3.,.05,1.);
            if(z.out.c<=0)throw Fault{36};
            Demand heatBill=bill(f,0,ta,th,u,z.q+z.adverse);
            if(std::abs(heatBill.pre-warmQ)>1.e-5)throw Fault{37};
            // Unrecuperated isolated housing. No heat sink role during uptake.
            double extra=heatCap*(th.t-ta.t);
            double elec=extra*(1.-(ta.t-5.)/(th.t+8.))/.5;
            p.extra+=extra;
            p.hold+=heatBill.hold;p.warm+=heatBill.pre;p.recovered+=heatBill.recovered;
            p.uniform+=heatBill.uniform+elec;p.graded+=heatBill.graded+elec;
            p.raw+=heatBill.noRec+elec;
            p.warmMax=max(p.warmMax,(warmQ+extra)/600.);
            p.hotMax=max(p.hotMax,z.hotMax); p.peakVol=max(p.peakVol,z.pumpMax);
            p.release+=z.work+purgeBill.W; p.suction+=z.pump;
            if(log){
                double accepted=z.out.c/(z.out.c+z.out.i)>=.995?z.out.c:0.;
                double warmLoad=(heatBill.pre-heatBill.recovered+extra)*elec_factor(th.t,ta.t)
                        +purgeBill.W/.70+p.idleHeat-startIdle;
                double hotLoad=heatBill.hold*elec_factor(th.t,ta.t)+z.work/.70;
                double denseLoad=3.6*accepted*MW*61.99102695/.75;
                for(int j=0;j<60;j++){
                    grid[(i+j)/slots]+=warmLoad/60.;
                    grid[(i+60+j)/slots]+=hotLoad/60.;
                    grid[(i+120+j)/slots]+=denseLoad/60.;
                }
                for(auto [h,wk]:grid)
                    *log<<d.id<<','<<x.stress<<','<<x.hardware<<','<<p.n<<','<<h<<','<<wk
                    <<','<<b.feed-startFeed<<','<<c-c0-purgeBill.out.c<<','<<z.out.c<<','
                    <<accepted<<','<<p.idleHeat-startIdle<<','<<started<<','<<i<<','
                    <<warmLoad<<','<<hotLoad<<','<<denseLoad<<'\n';
            }
            b.c+=z.out.c;b.w+=z.out.w;b.lost+=purgeBill.out.c;
            out.collect(z.out);++p.n;
            c0=z.end.n.c;w0=z.end.n.w;
            i+=lag;
        }
    }catch(Fault e){fault=e.type;}catch(std::runtime_error& e){fault=11;}
    double delta=c0-initial+b.unrecovered;
    double check=b.removed-b.lost-b.c-delta;
    if(!fault && (std::abs(check)>1e-4||i>end))throw std::runtime_error("carbon or clock");
    double credit=max(0.,out.delivered+min(0.,delta));
    std::cout<<d.id<<','<<x.site<<','<<x.stress<<','<<x.hardware<<','<<x.Lmm<<','<<fault
      <<','<<double(i)/slots<<','<<p.n<<','<<p.lower<<','<<double(b.pause)/slots<<','<<b.hours
      <<','<<b.air<<','<<b.feed<<','<<b.removed<<','<<b.fan<<','<<b.lost<<','<<b.c<<','<<b.w
      <<','<<delta<<','<<check<<','<<out.dry<<','<<out.rejected<<','<<out.delivered<<','<<credit
      <<','<<p.hold<<','<<p.warm<<','<<p.recovered<<','<<p.extra<<','<<p.idleHeat<<','<<p.release
      <<','<<p.uniform<<','<<p.graded<<','<<p.raw<<','<<p.suction<<','<<p.hotMax*10
      <<','<<p.warmMax*10<<','<<p.peakVol*600<<'\n'<<std::flush;
}
int main(int argc,char**argv){
    std::map<string,History> records;
    bool meter=argc==2;
    std::ifstream in(meter?"../market/clock.csv":"../relay/validation.csv");
    std::ofstream energy;
    if(meter){
        energy.open(argv[1]);
        energy<<std::setprecision(13)<<"recipe,stress,hardware,cycle,hour,grid_kJ,feed,net,discharge,accepted,gap_kJ,start,regen,preheat_kJ,release_kJ,dense_kJ\n";
    }
    std::string line;std::getline(in,line);
    int count=0;
    for(;std::getline(in,line);++count){
        std::replace(line.begin(),line.end(),',',' ');
        std::istringstream s(line);
        int id;string tag;Hour h;
        if(!(s>>tag>>id>>h.c>>h.a>>h.p))return 2;
        records[tag].at(id)=h;
    }
    if(count!=(meter?8784:8760*8))return 3;
    Case x;
    std::cout<<std::setprecision(12)<<"recipe,site,stress,hardware,Lmm,fault,last_h,n,lower,pause,exposure,volume,"
       "feed,removed,fan,purge,C,W,inventory,residual,worst_dry,reject,delivered,credit,hold,warm,recovered,"
       "casing,gap,evacuation,uniform,graded,raw,suction,peak_W10,preheat_W10,peak_Lmin10\n";
    while(x.read(std::cin))simulate(records.at(x.site),x,meter?&energy:nullptr);
}
