#include "electricity.hpp"
int main(int argc,char**argv){
    Design d;
    std::ofstream log;
    if(argc>1){
        log.open(argv[1]);log<<std::setprecision(11)
         <<"recipe,stress,T,RH,cycles,hours,feed,CO2,H2O,recovery,purity,hot,low,lean_C,lean_W,events,"
           "fan_kJ,evacuation_kJ,ramp_kJ,hold_kJ,recovered_kJ,uniform_kJ,graded_kJ,peak_W_10g,peak_L_min_10g\n";
    }
    std::cout<<std::setprecision(11)
       <<"recipe,stress,code,kg,water,release,fan,linear,quad,net_GJ,hold_GJ,no_recovery,uniform,graded,peak_W,peak_L_min,dry,recovery,balance\n";
    while(d.read(std::cin)){
        for(int stress:{1,0}){
            std::cout<<d.id<<','<<stress<<',';
            try{
                Annual g=grid(d,stress,argc>1?1.:2.,argc>1?&log:nullptr);
                std::cout<<"0,"<<g.kg<<','<<g.water<<','<<g.p<<','<<g.fan<<','<<g.lin<<','<<g.quad
                    <<','<<g.duty<<','<<g.first<<','<<g.unused<<','<<g.uniform<<','<<g.graded
                    <<','<<g.peak<<','<<g.pump<<','<<g.mins<<','<<g.rec<<','<<g.error<<'\n';
            }catch(Fault x){std::cout<<x.type<<'\n';break;}
            catch(std::runtime_error& x){std::cout<<"11\n";break;}
        }
        std::cout<<std::flush;
    }
}
