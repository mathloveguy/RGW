// Annual policy comparison. Each policy sees the same sequence of candidate
// start hours, then its own physical lean inventory and actual cycle times.
#include "recipe.hpp"
void schedule(const History& z,const std::string& site,int type,double aim,
              int policy,Card card,const Lines* l){
    Data f("../amine");
    bool hypothetical=type>=0;
    Settings fixed=hypothetical?card.adapt(25.):control[-type-1];
    Rates k;
    double cap=1.;
    if(hypothetical){
        cap=type==3?1.:(type==2?4.:1.)*card.water;
        k.heatC=card.h;k.kc=(type==3?1.:card.k*.5);
        f.s={{log(1000./card.half),card.h,card.capacity}};
        f.cap*=cap;
    }
    const int v=hypothetical?0:1;
    double c0=hypothetical?.75715:(type==-1?.064:.23);
    double w0=hypothetical?1.e-7:(type==-1?.09:.41);
    const double begin=c0;
    double feed=0,Y=0,ads=0,purge=0,air=0,water=0,eFan=0,ePump=0,raw=0,sens=0;
    int n=0,declined=0;
    double minQ=1.,maxT=0,contact=0;
    int lag=hypothetical?slots/2:3*slots/4;
    int noEnd=0;
    for(int i=0;i<nh*slots;){
        int h=i/slots;
        if(!z[h].eligible(false)){i=(h+1)*slots;continue;}
        try{
            Roll a=traverse(z,i,false,f,v,fixed,c0,w0,aim,k,policy);
            if(i+a.steps+lag>nh*slots)break;
            if(a.w>=13.75*cap)throw Fault{13};
            const auto& last=z[(i+a.steps-1)/slots];
            Air b=last.air();
            double cold=max(Tref,b.t+5.);
            Settings m=hypothetical?card.adapt(last.c):fixed;
            Temp ta(f,v,b.t),th(f,v,m.hot+273.15);
            Mol rich{a.c,a.w,b.pi*(ta.gas+ta.kn)};
            Release x=desorb(ta,th,rich,2.,cold,m.end,.05,true);
            Mol out=x.product.out;
            if(x.hot.p.total()>250.||x.hot.p.c>100.||out.c<=0.||
               out.c/(out.c+out.i)<.995)throw Fault{12};
            double net=a.c-c0-x.purge.out.c;
            if(net<(aim-.005)*a.fed || x.product.Q<x.sensible)throw Fault{16};
            double hi=hypothetical?std::cbrt(atm*atm*m.end):l[-type-1].high;
            double lo=hypothetical?std::cbrt(atm*m.end*m.end):l[-type-1].low;
            eFan+=a.W;ePump+=header(x,cold,hi,lo);raw+=x.product.Q;sens+=x.sensible;
            air+=a.air;water+=out.w;
            minQ=min(minQ,out.c/(out.c+out.i));
            maxT=max(maxT,a.peak);contact+=a.h;
            ads+=a.c-c0;feed+=a.fed;purge+=x.purge.out.c;Y+=out.c;
            c0=x.end.n.c;w0=x.end.n.w;n++;
            i+=a.steps+lag;
        }catch(Fault x){declined++;noEnd+=x.type==5;i=(h+1)*slots;}
        catch(std::runtime_error& e){declined++;i=(h+1)*slots;}
    }
    double residual=Y+purge+c0-begin-ads;
    if(std::abs(residual)>1.e-4)throw std::runtime_error("carbon closure");
    std::cout<<site<<','<<type<<','<<aim<<','<<policy<<','<<n<<','<<declined<<','<<noEnd<<','
       <<contact<<','<<air<<','<<feed<<','<<Y<<','<<Y-max(0.,begin-c0)<<','<<water<<','
       <<c0-begin<<','<<residual<<','<<eFan<<','<<ePump<<','<<raw<<','<<sens<<','
       <<(n?minQ:0.)<<','<<(n?maxT-273.15:0.)<<'\n'<<std::flush;
}
int main(int argc,char**argv){
    std::map<std::string,History> weather;
    std::string site;int h;
    Hour r;
    std::ifstream in(argv[1]);
    while(in>>site>>h>>r.c>>r.a>>r.p)weather[site][h]=r;
    if(weather.size()!=5)throw std::runtime_error("need five weather histories");
    Card c;
    if(!(std::cin>>c.capacity>>c.half>>c.h>>c.water>>c.k>>c.ratio>>c.hot>>c.end))return 1;
    std::cout<<std::setprecision(12)
       <<"site,type,aim,law,n,rejected,no_air_endpoint,exposure,air_m3,feed,Y,credit,w,delta,residual,fan,pump,raw,sensible,min_dry,peak_C\n";
    auto p=settings("../amine/settings.csv");
    for(int type:{2,3,1,-1,-2})for(const auto& [name,z]:weather){
        for(int law:{1,2})schedule(z,name,type,.75,law,c,p.data());
        for(double aim:{.50,.65})schedule(z,name,type,aim,0,c,p.data());
    }
}
