// Quantitative targets for a future substance. No known material is assigned
// simultaneous capacity, speed, affinity, hydrophobicity, durability and price.
#include "../amine/cycle.hpp"
using namespace eq;
int main(){
    Data original("../amine");
    int i,v,n; double t,a,M,p50,h,water,speed,ratio,hot,end;
    std::cout<<std::setprecision(10)
           <<"id,v,T,a,fault,cycles,error,feed,cAds,wAds,cLeft,wLeft,Y,water,inert,loss,"
             "hours,peak_C,peak_RH,face_m3,fan_kJ,recovery,purity,closed_kPa,closed_c_kPa,closed_w_kPa,"
             "Q_kJ,sensible_kJ,warm_kJ,purge_kJ,one_kJ,two_kJ,three_kJ,var_kJ,fan_lin,fan_quad\n";
    while(std::cin>>i>>v>>t>>a>>M>>p50>>h>>n>>water>>speed>>ratio>>hot>>end){
        Data data=original;
        data.hill=v?1:n;
        data.s={{log(1000./p50),h,M}};
        data.cap*=water;
        if(n!=1&&n!=2&&n!=4&&n!=8)throw std::runtime_error("Use powers of two");
        Mode m; m.depth=.01; m.speed=ratio*.01; m.target=.75;
        Rates k; k.heatC=h; k.kc=speed*(v?.5:1.);
        std::cout<<i<<','<<v<<','<<t<<','<<a<<',';
        try{
            Air feed(t+273.15,a,100.);
            double cold=max(Tref,feed.t+5.);
            Cycle c=run(data,0,feed,m,k,hot+273.15,end,2.,24,10.,.05,.0003);
            const auto& u=c.ad; const auto& x=c.el; const auto& s=x.product;
            // The inventory test rescales with water capacity, not carbon sites.
            if(u.w>=13.75*water)throw Fault{13};
            double p2=std::sqrt(atm*end);
            double p31=std::cbrt(atm*atm*end),p32=std::cbrt(end*end*atm);
            std::cout<<"0,"<<c.count<<','<<c.err<<','<<u.fed<<','<<u.c<<','<<u.w<<','
            <<x.end.n.c<<','<<x.end.n.w<<','<<s.out.c<<','<<s.out.w<<','<<s.out.i<<','<<x.purge.out.c
            <<','<<u.h<<','<<u.peak-273.15<<','<<u.peakRh<<','<<u.air<<','<<u.W
            <<','<<c.recovery()<<','<<c.pure()<<','<<x.hot.p.total()<<','<<x.hot.p.c<<','<<x.hot.p.w
            <<','<<s.Q<<','<<x.sensible<<','<<x.heatup<<','<<x.purge.W
            <<','<<header(x,cold)<<','<<header(x,cold,p2)<<','<<header(x,cold,p31,p32)
            <<','<<s.W+x.purge.W<<','<<u.linear<<','<<u.quad<<'\n';
        }catch(Fault e){std::cout<<e.type<<'\n';}
        catch(std::exception& e){std::cout<<"11\n";}
    }
    return 0;
}
