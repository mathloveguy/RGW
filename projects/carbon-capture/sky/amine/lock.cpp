#include "lock.hpp"
int main(int argc,char** argv){
    Data data;
    std::cout<<std::setprecision(10);
    if(argc>1&&std::string(argv[1])=="select"){
        std::cout<<"design,accepted,two,three_high,three_low,one_kWh,two_kWh,three_kWh,variable_kWh\n";
        for(auto& d:control)select(data,d);
        return 0;
    }
    auto lines=settings();
    std::cout<<"site,hour,v,design,T,a,P,fault,cycles,error,feed,cAds,wAds,cLeft,wLeft,Y,water,inert,loss,"
        "hours,peak_C,peak_RH,face_m3,fan_kJ,recovery,purity,closed_kPa,closed_c_kPa,closed_w_kPa,"
        "Q_kJ,sensible_kJ,warm_kJ,purge_kJ,one_kJ,two_kJ,three_kJ,var_kJ,vap_m3,eq_kPa,"
        "C_resid,W_resid,first_kJ,fan_lin,fan_quad\n";
    int h,v,d,N,j=0;
    std::string site;
    double t,rh,p,dt,step,tol,rate;
    while(std::cin>>site>>h>>v>>d>>t>>rh>>p>>N>>dt>>step>>tol>>rate){
        const auto& m=control[d]; auto l=lines[d];
        std::cout<<site<<','<<h<<','<<v<<','<<m.name<<','<<t<<','<<rh<<','<<p<<',';
        try{
            Air a(t+273.15,rh,p);
            double cold=max(Tref,a.t+5.);
            auto c=simulate(data,a,v,m,N,dt,step,tol,rate);
            const auto& u=c.ad; const auto& x=c.el; const auto& s=x.product;
            std::cout<<"0,"<<c.count<<','<<c.err<<','<<u.fed<<','<<u.c<<','<<u.w<<','
            <<x.end.n.c<<','<<x.end.n.w<<','<<s.out.c<<','<<s.out.w<<','<<s.out.i<<','<<x.purge.out.c
            <<','<<u.h<<','<<u.peak-273.15<<','<<u.peakRh<<','<<u.air<<','<<u.W
            <<','<<c.recovery()<<','<<c.pure()<<','<<x.hot.p.total()<<','<<x.hot.p.c<<','<<x.hot.p.w
            <<','<<s.Q<<','<<x.sensible<<','<<x.heatup<<','<<x.purge.W
            <<','<<header(x,cold)<<','<<header(x,cold,l.two)<<','<<header(x,cold,l.high,l.low)
            <<','<<s.W+x.purge.W<<','<<s.vol<<','<<exp(s.ln/s.out.c)
            <<','<<u.balance<<','<<u.balanceW<<','<<x.purge.Q<<','<<u.linear<<','<<u.quad<<'\n';
        }catch(Fault e){std::cout<<e.type<<'\n';}
        catch(std::exception& e){std::cout<<"11\n";}
        if(++j%128==0)std::cout.flush();
    }
    return 0;
}
