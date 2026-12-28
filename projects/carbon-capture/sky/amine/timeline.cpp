#include "timeline.hpp"
Double recover(const Data& f,int v,const Settings& m,const Air& a,const Roll& r,double p1){
    Double x{}; x.ad=r;
    Temp b(f,v,a.t),u(f,v,338.15),h(f,v,m.hot+273.15);
    double cold=max(Tref,a.t+5.);
    Mol n{r.c,r.w,(b.gas+b.kn)*a.pi};
    if(p1>0){
        try{x.first=desorb(b,u,n,2.,cold,p1,.05,true); x.split=true;}
        catch(Fault e){if(e.type!=7)throw;}
    }
    if(x.split){
        auto& z=x.last;
        z.hot=warm(u,x.first.end,h,z.product.Q);
        z.heatup=z.product.Q;
        vent(h,z.hot,m.end,.05,cold,true,z);
    }else{
        x.last=desorb(b,h,n,2.,cold,m.end,.05,true);
    }
    if(max(x.first.hot.p.total(),x.last.hot.p.total())>250. ||
       max(x.first.hot.p.c,x.last.hot.p.c)>100. || x.purity()<.995) throw Fault{12};
    return x;
}
struct Totals {
    int n=0,split=0,declined=0,missing=0,seams=0;
    double Y=0,w=0,nc=0,Cin=0,ads=0,purge=0,fan=0,raw=0,h=0,peak=0,air=0,hold=0;
    double Q[3]={},high[3]={},W[3]={},quality=1,low=1;
    double err=0,errW=0;
    std::array<int,18> failures{};
};
void annual(const Data& f,const History& z,const std::string& site,int v,int d,
            bool core,double aim,int warm,int added,Lines lines){
    Settings m=control[d];
    double c0=d?.23:.064, w0=d?.41:.09;
    const double first=c0;
    Totals x;
    for(int i=0;i<nh*slots;){
        int h=i/slots;
        const Hour& input=z[h];
        if(!input.eligible(core)){i=(h+1)*slots;continue;}
        try{
            Roll a=traverse(z,i,core,f,v,m,c0,w0,aim);
            const auto& end=z[(i+a.steps-1)/slots];
            Air b=end.air();
            double cold=max(Tref,b.t+5.);
            Double r=recover(f,v,m,b,a,warm);
            int wait=(45+(r.split?added:0))*60/stepSeconds;
            if(i+a.steps+wait>nh*slots)break;
            double bleed=r.first.purge.out.c+r.last.purge.out.c;
            double net=a.c-c0-bleed;
            if(net<.745*a.fed || r.out().c<=0.)throw Fault{16};
            double Q[3],H[3],W[3];
            for(int j=0;j<3;j++){
                auto gas=collect(r,m,65.,lines,j+1);
                auto q=match(f,v,r,gas,end.c,65.,m.hot,8.,cold-273.15);
                Q[j]=q.ext; H[j]=q.high;
                W[j]=work(gas,cold)+r.first.purge.W+r.last.purge.W;
            }
            for(int j=0;j<3;j++){x.Q[j]+=Q[j];x.high[j]+=H[j];x.W[j]+=W[j];}
            x.seams+=(i+a.steps-1)/slots!=h;
            x.n++;x.split+=r.split;
            x.Cin+=a.fed; x.ads+=a.c-c0; x.purge+=bleed;
            x.Y+=r.out().c;x.w+=r.out().w; x.nc+=r.out().i;
            x.air+=a.air;x.raw+=r.gross();x.h+=a.h;x.hold+=double(wait)/slots;
            x.fan+=a.W;x.peak=max(x.peak,a.peak-273.15);
            x.err=max(x.err,std::abs(a.balance)); x.errW=max(x.errW,std::abs(a.balanceW));
            x.quality=min(x.quality,r.purity());
            x.low=min(x.low,net/a.fed);
            c0=r.last.end.n.c;w0=r.last.end.n.w;
            i+=a.steps+wait;
        }catch(Fault e){
            x.failures[e.type]++;x.declined++;i=(h+1)*slots;
        }catch(std::runtime_error& er){
            x.failures[11]++;x.declined++;i=(h+1)*slots;
        }
    }
    double credit=x.Y-max(0.,first-c0);
    if(std::abs(x.ads-x.purge-x.Y-(c0-first))>1.e-4)throw std::runtime_error("annual carbon closure");
    std::cout<<site<<','<<m.name<<','<<v<<','<<(core?"core":"expanded")<<','<<aim<<','<<warm<<','<<added
       <<','<<x.n<<','<<x.split<<','<<x.seams<<','<<x.declined<<','<<x.h<<','<<x.hold<<','<<x.Cin<<','<<x.ads
       <<','<<x.purge<<','<<x.Y<<','<<credit<<','<<(c0-first)<<','<<x.w<<','<<x.nc
       <<','<<x.quality<<','<<x.low<<','<<x.peak<<','<<x.air<<','<<x.raw<<','<<x.fan;
    for(int j=0;j<3;j++)std::cout<<','<<x.Q[j]<<','<<x.high[j]<<','<<x.W[j];
    std::cout<<','<<x.err<<','<<x.errW;
    for(int i=1;i<17;i++)std::cout<<','<<x.failures[i];
    std::cout<<'\n'<<std::flush;
}
int main(int argc,char**argv){
    std::map<std::string,History> weather;
    std::string site;int h;
    Hour r;
    std::ifstream in(argv[1]);
    while(in>>site>>h>>r.c>>r.a>>r.p)weather[site][h]=r;
    if(weather.size()!=5)throw std::runtime_error("need five weather histories");
    Data f; auto lines=settings();
    std::cout<<std::setprecision(12)
        <<"site,design,v,window,aim,warm,minutes,cycles,splits,seams,declined,air_h,hold_h,feed,adsorbed,purged,"
          "gas,credit,inventory,water,inert,min_purity,least_uptake,peak_C,air_m3,raw,fan,Q1,H1,W1,"
          "Q2,H2,W2,Q3,H3,W3,errC,errW";
    for(int i=1;i<17;i++)std::cout<<",code"<<i;
    std::cout<<'\n';
    int d,v,core,warm,added;double aim;
    while(std::cin>>site>>d>>v>>core>>aim>>warm>>added)
        annual(f,weather.at(site),site,v,d,core,aim,warm,added,lines[d]);
}
