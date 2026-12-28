#include "face.hpp"
using namespace eq;
int main(int argc,char** argv){
    Data f;
    int v=std::stoi(argv[1]);
    Air a(std::stod(argv[2])+273.15,std::stod(argv[3]),atm);
    Mode m; m.depth=std::stod(argv[4]); m.speed=std::stod(argv[5]);
    int N=std::stoi(argv[6]); double dt=std::stod(argv[7]);
    m.target=std::stod(argv[8]); m.late=std::stod(argv[9]);
    std::cout<<"s,speed,c,w,max_C,out_C,pc,pw,frac,avg,W_kJkg\n";
    try{
        Roll r=contact(f,v,a,m,Rates(),.15,.33,N,dt,&std::cout);
        std::cerr<<r.h<<" h  C,W "<<r.c<<" "<<r.w<<" avg "<<r.frac<<" Tpeak "<<r.peak-273.15
          <<" imbalance "<<r.balance<<" "<<r.balanceW<<" fan "<<r.W/((r.c-.15)*MW*3.6)
          <<" kWh/t. iterations "<<double(r.iters)/(r.steps*N)<<"\n";
    }catch(Fault x){std::cerr<<"fault "<<x.type<<"\n";}
}
