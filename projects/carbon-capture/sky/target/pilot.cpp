#include "recipe.hpp"
void play(const History& z,const std::string& site,int stress,bool core,
          double aim,Card card,std::ostream& tr,std::ostream& summary){
    Data f("../amine");
    if(stress==1||stress==2||stress==4)card.k*=.5;
    if(stress==2)card.water*=4;
    if(stress==3){card.water=1.;card.k=1.;}
    if(stress==4)card.capacity*=.75;
    f.s={{log(1000./card.half),card.h,card.capacity}};
    f.cap*=card.water;
    Rates k;k.kc=card.k;k.heatC=card.h;
    double c0=.75715,w0=1.e-7,begin=c0,feed=0,Y=0,ads=0,purge=0;
    int n=0;
    std::array<int,20> faults{};
    const auto fixed=card.adapt(25.);
    int lag=slots/2;
    for(int i=0;i<nh*slots;){
        int h=i/slots;
        if(!z[h].eligible(core)){i=(h+1)*slots;continue;}
        try{
            Roll a=traverse(z,i,core,f,0,fixed,c0,w0,aim,k);
            if(i+a.steps+lag>nh*slots)break;
            if(a.w>=13.75*card.water)throw Fault{13};
            const Hour& last=z[(i+a.steps-1)/slots];
            Air b=last.air();
            double cold=max(Tref,b.t+5.);
            auto m=card.adapt(last.c);
            Temp ta(f,0,b.t),th(f,0,m.hot+273.15);
            Mol rich{a.c,a.w,b.pi*(ta.gas+ta.kn)};
            Release x=desorb(ta,th,rich,2.,cold,m.end,.05,true);
            Mol out=x.product.out;
            if(x.hot.p.total()>250.||x.hot.p.c>100.||out.c<=0.||
               out.c/(out.c+out.i)<.995)throw Fault{12};
            double net=a.c-c0-x.purge.out.c;
            if(net<.745*a.fed || x.product.Q<x.sensible)throw Fault{16};
            double p31=std::cbrt(atm*atm*m.end),p32=std::cbrt(atm*m.end*m.end);
            tr<<site<<','<<stress<<','<<core<<','<<aim<<','<<i<<','<<a.steps<<','
              <<a.fed<<','<<net<<','<<out.c<<','<<out.w<<','<<out.i<<','<<a.W<<','
              <<header(x,cold,p31,p32)<<','<<x.product.Q<<','<<x.sensible<<','
              <<last.c<<','<<m.hot<<','<<m.end<<','<<x.hot.p.total()<<','<<x.hot.p.c<<','
              <<a.peak-273.15<<','<<a.air<<'\n';
            ads+=a.c-c0;feed+=a.fed;purge+=x.purge.out.c;Y+=out.c;
            c0=x.end.n.c;w0=x.end.n.w;n++;
            i+=a.steps+lag;
        }catch(Fault x){faults[x.type]++;i=(h+1)*slots;}
        catch(std::runtime_error& e){faults[11]++;i=(h+1)*slots;}
    }
    double residual=Y+purge+c0-begin-ads;
    if(std::abs(residual)>1.e-4)throw std::runtime_error("carbon closure");
    summary<<site<<','<<stress<<','<<core<<','<<aim<<','<<n<<','<<feed<<','<<Y
           <<','<<Y-max(0.,begin-c0)<<','<<c0-begin<<','<<residual;
    for(int i=1;i<=16;i++)summary<<','<<faults[i];
    summary<<'\n'<<std::flush;
    tr.flush();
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
    std::ofstream tr(argv[2]);
    tr<<std::setprecision(11)<<"site,stress,core,aim,start,steps,feed,net,Y,w,i,fan,work,Q,sensible,T,hot,end,pmax,pC,peak,flow\n";
    std::cout<<std::setprecision(12)<<"site,stress,core,aim,n,feed,Y,credit,delta,residual";
    for(int i=1;i<=16;i++)std::cout<<",fault"<<i;
    std::cout<<'\n';
    for(int stress:{1,0,2,3,4})for(auto& [name,z]:weather){
        play(z,name,stress,false,.75,c,tr,std::cout);
        if(stress==1){
            play(z,name,stress,true,.75,c,tr,std::cout);
            play(z,name,stress,false,.80,c,tr,std::cout);
        }
    }
}
