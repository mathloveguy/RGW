// Stream one space-delimited design per line. Per-cycle values per kg dry media.
#include "cycle.hpp"
using namespace eq;
int main(){
    Data data;
    int v,N,id;
    double t,rh,P,high,end,pAir,dt,eps,tol;
    Mode m; Rates k;
    std::cout<<std::setprecision(10)<<"id,fault,cycles,error,feed,cAds,wAds,cLeft,wLeft,Y,water,inert,loss,"
        "hours,peak_C,peak_RH,face_m3,fan_kJ,recovery,purity,closed_kPa,closed_c_kPa,closed_w_kPa,"
        "Q_kJ,sensible_kJ,warm_kJ,purge_kJ,one_kJ,two_kJ,p2,three_kJ,p31,p32,var_kJ,vap_m3,eq_kPa,"
        "C_resid,W_resid,first_kJ,fan_lin,fan_quad\n";
    while(std::cin>>id>>v>>t>>rh>>P>>m.depth>>m.speed>>m.target>>m.late>>m.turn
          >>high>>end>>pAir>>k.kc>>k.kw>>N>>dt>>eps>>tol){
        try{
            Air a(t+273.15,rh,P);
            double cold=max(Tref,a.t+5.);
            auto c=run(data,v,a,m,k,high+273.15,end,pAir,N,dt,eps,tol);
            const auto& u=c.ad; const auto& x=c.el;
            const auto& s=x.product;
            auto two=headers(x,cold,false),three=headers(x,cold,true);
            std::cout<<id<<",0,"<<c.count<<','<<c.err<<','<<u.fed<<','<<u.c<<','<<u.w<<','
            <<x.end.n.c<<','<<x.end.n.w<<','<<s.out.c<<','<<s.out.w<<','<<s.out.i<<','<<x.purge.out.c
            <<','<<u.h<<','<<u.peak-273.15<<','<<u.peakRh<<','<<u.air<<','<<u.W
            <<','<<c.recovery()<<','<<c.pure()<<','<<x.hot.p.total()<<','<<x.hot.p.c<<','<<x.hot.p.w
            <<','<<s.Q<<','<<x.sensible<<','<<x.heatup<<','<<x.purge.W
            <<','<<header(x,cold)<<','<<two.W<<','<<two.high<<','<<three.W<<','<<three.high
            <<','<<three.low<<','<<s.W+x.purge.W<<','<<s.vol<<','<<exp(s.ln/s.out.c)
            <<','<<u.balance<<','<<u.balanceW<<','<<x.purge.Q<<','<<u.linear<<','<<u.quad<<'\n';
        }catch(Fault e){std::cout<<id<<','<<e.type<<'\n';}
        catch(std::exception& e){std::cout<<id<<",11\n";}
        if(id%64==0)std::cout.flush();
    }
}
