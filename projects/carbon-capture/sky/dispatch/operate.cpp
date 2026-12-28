// Non-anticipating controller. Failed discharges enter the ledger.
// Closed pauses preserve the entire bed state, even across a weather gap.
#include "../target/recipe.hpp"
#include "meter.hpp"
void operate(const History& z,const string& site,int type,double aim,int law,
             int offset,Card card,const Lines* lines){
    Data f("../amine");
    bool prototype=type>0;
    Settings fixed=prototype?card.adapt(25.):control[-type-1];
    Rates k;
    double cap=1.;
    if(prototype){
        cap=type==3?1.:(type==2?4.:1.)*card.water;
        k.heatC=card.h;k.kc=type==3?1.:card.k*.5;
        f.s={{log(1000./card.half),card.h,card.capacity}};
        f.cap*=cap;
    }
    const int v=prototype?0:1;
    double c0=prototype?.75715:(type==-1?.064:.23);
    double w0=prototype?1.e-7:(type==-1?.09:.41);
    const double begin=c0;
    Book b;
    int lag=prototype?slots/2:3*slots/4;
    int fault=0;
    int i=0,it=0;
    constexpr int end=nh*slots;
    try{
        while(i+lag<end){
            if(!z[i/slots].eligible(false)){
                int j=(1+i/slots)*slots;
                b.weatherIdle+=j-i;i=j;continue;
            }
            std::array<Bulk,nz> bed;
            for(auto& q:bed)q={c0,w0,z[i/slots].c+273.15};
            b.starts++;
            Monitor monitor(law,aim,offset);
            bool finish=false;
            while(i+lag<end){
                const Hour& hour=z[i/slots];
                if(!hour.eligible(false)){
                    int j=(1+i/slots)*slots;
                    b.pause+=j-i; ++b.gaps;i=j;continue;
                }
                Air a=hour.air();
                double vel=fixed.velocity*monitor.factor, vol=vel*stepSeconds/(476.*fixed.L);
                double F=a.pi*vol/(R*a.t),cin=a.pc*vol/(R*a.t);
                Parcel g{a.pc,a.pw,a.t};
                for(auto& cell:bed){
                    g=update(f,v,cell,g,a.p,F*nz,stepSeconds,k,b.wet,it);
                    b.peak=max(b.peak,cell.t);
                }
                double gain=cin-F*g.pc/(a.p-g.pc-g.pw);
                b.fan+=vol*(ergun(a,vel,fixed.L)+10.)/700.;
                b.air+=vol;b.feed+=cin;b.removed+=gain;b.hours+=1./slots;
                ++i;
                if(monitor.observe(cin,gain)){finish=true;break;}
            }
            double c=0,w=0;
            for(const auto& q:bed){c+=q.c;w+=q.w;}
            c/=nz;w/=nz;
            if(!finish){b.unrecovered=c-c0;break;}
            if(w>=13.75*cap||b.peak>338.15)throw Fault{15};
            const Hour& last=z[(i-1)/slots];
            Air a=last.air();
            double cold=max(Tref,a.t+5.);
            Settings m=prototype?card.adapt(last.c):fixed;
            Temp ta(f,v,a.t),th(f,v,m.hot+273.15);
            Release r=desorb(ta,th,{c,w,a.pi*(ta.gas+ta.kn)},2.,cold,m.end,.05,true);
            Mol out=r.product.out;
            if(r.hot.p.total()>250.||r.hot.p.c>100.||out.c<=0.)throw Fault{12};
            if(r.product.Q<r.sensible)throw Fault{16};
            double hi=prototype?std::cbrt(atm*atm*m.end):lines[-type-1].high;
            double lo=prototype?std::cbrt(atm*m.end*m.end):lines[-type-1].low;
            double mid=prototype?std::sqrt(atm*m.end):lines[-type-1].two;
            b.one+=header(r,cold);b.two+=header(r,cold,mid);b.three+=header(r,cold,hi,lo);
            b.gross+=r.product.Q;b.sens+=r.sensible;
            b.c+=out.c;b.w+=out.w;b.inn+=out.i;b.lost+=r.purge.out.c;
            for(auto& recv:b.batch)recv.collect(out);
            c0=r.end.n.c;w0=r.end.n.w;
            ++b.cycles;i+=lag;
        }
    }catch(Fault e){fault=e.type;}catch(std::runtime_error& e){fault=11;}
    double change=c0-begin+b.unrecovered;
    double residual=b.removed-b.lost-b.c-change;
    if(!fault && (std::abs(residual)>1.e-4||i>end))throw std::runtime_error("annual carbon closure or time");
    for(auto& recv:b.batch){
        recv.flush();
        double credit=max(0.,recv.delivered+min(0.,change));
        std::cout<<site<<','<<type<<','<<aim<<','<<law<<','<<offset<<','<<recv.cap<<','<<fault
            <<','<<double(i)/slots<<','<<b.starts<<','<<b.cycles<<','<<double(b.pause)/slots<<','
            <<double(b.weatherIdle)/slots<<','<<b.hours<<','<<b.air<<','<<b.feed<<','<<b.removed
            <<','<<b.lost<<','<<b.c<<','<<b.w<<','<<b.inn<<','<<change<<','<<residual<<','<<b.fan
            <<','<<b.one<<','<<b.two<<','<<b.three<<','<<b.gross<<','<<b.sens<<','<<b.peak-273.15
            <<','<<recv.dry<<','<<recv.rejected<<','<<recv.delivered<<','<<credit<<'\n';
    }
    std::cout<<std::flush;
}
int main(int argc,char** argv){
    std::map<string,History> weather;
    string site;int h;
    Hour r;
    std::ifstream in(argv[1]);
    while(in>>site>>h>>r.c>>r.a>>r.p)weather[site][h]=r;
    if(weather.size()!=5)throw std::runtime_error("need five weather histories");
    Card c;
    if(!(std::cin>>c.capacity>>c.half>>c.h>>c.water>>c.k>>c.ratio>>c.hot>>c.end))return 1;
    std::cout<<std::setprecision(12)
       <<"site,type,aim,feedback,offset,block,fault,last_h,starts,cycles,pause_h,idle_h,feed_h,air_m3,feed,removed,purge,C,W,inert,delta,residual,fan,one,two,three,raw,sensible,peak_C,worst_dry,rejected,delivered,credit\n";
    auto p=settings("../amine/settings.csv");
    int type,law,offset;double aim;
    while(std::cin>>site>>type>>aim>>law>>offset)
        operate(weather.at(site),site,type,aim,law,offset,c,p.data());
}
