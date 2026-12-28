// Two locked designs, four joint laws and a focused refinement at 25 C, 50% RH.
#include "lock.hpp"
int main(int argc,char**argv){
    Data f;
    auto l=settings();
    std::string dest=argc>1?argv[1]:".";
    std::ofstream obs(dest+"/assay.csv"),cuts(dest+"/slices.csv");
    obs<<std::setprecision(10)<<"design,model,cells,dt,step,k_relative,periods,err,Y,w,i,loss,feed,recovery,dry,"
             "contact_h,air_m3,fan_kWh,closed_kPa,closed_CO2,closed_water,peak_C,"
             "heat_up_kJ,heat_kJ,sensible_kJ,heat_GJ,cold_W_kWh,one_kWh,two_kWh,three_kWh,var_kWh,"
             "end_C_mol,end_W_mol,gas_volume_m3,max_abs_mol\n";
    cuts<<std::setprecision(12)<<"design,model,slice,minimum_kPa,CO2_mol,water_mol,inert_mol\n";
    Air air(298.15,.5,100.);
    for(int d=0;d<2;d++)for(int v=0;v<4;v++)for(int a=0;a<4;a++){
        if(v!=1 && a)continue;
        auto m=control[d]; auto p=l[d];
        int N=(a==1?56:28);
        double dt=(a==1?5.:10.),step=(a==1?.025:.05),tol=(a==1?.00005:.0003);
        double k=(a==2?.5:(a==3?2.:1.));
        try{
            Cycle c=simulate(f,air,v,m,N,dt,step,tol,k);
            const auto& r=c.ad; const auto& x=c.el; const auto& s=x.product;
            double kg=MW*s.out.c,z=3.6*kg,Tk=303.15;
            double balance=max(std::abs(r.balance),std::abs(r.balanceW));
            balance=max(balance,std::abs(r.c-x.end.n.c-x.purge.out.c-s.out.c));
            balance=max(balance,std::abs(r.w-x.end.n.w-x.purge.out.w-s.out.w));
            obs<<m.name<<','<<v<<','<<N<<','<<dt<<','<<step<<','<<k<<','<<c.count<<','<<c.err<<','
               <<s.out.c<<','<<s.out.w<<','<<s.out.i<<','<<x.purge.out.c<<','<<r.fed
               <<','<<c.recovery()<<','<<c.pure()<<','<<r.h<<','<<r.air<<','<<r.W/z
               <<','<<x.hot.p.total()<<','<<x.hot.p.c<<','<<x.hot.p.w<<','<<r.peak-273.15
               <<','<<x.heatup<<','<<s.Q<<','<<x.sensible<<','<<s.Q/(kg*1e3)<<','<<x.purge.W/z
               <<','<<header(x,Tk)/z<<','<<header(x,Tk,p.two)/z
               <<','<<header(x,Tk,p.high,p.low)/z<<','<<(s.W+x.purge.W)/z
               <<','<<x.end.n.c<<','<<x.end.n.w<<','<<s.vol<<','<<balance<<'\n';
            if(a==0){
                int idx=0;
                for(auto& x:c.el.stream){
                    cuts<<m.name<<','<<v<<','<<idx++<<','<<x.p<<','<<x.n.c<<','<<x.n.w<<','<<x.n.i<<'\n';
                }
            }
        }catch(Fault x){std::cerr<<m.name<<v<<" rate multiplier "<<k<<" failed, code "<<x.type<<"\n";}
    }
}
