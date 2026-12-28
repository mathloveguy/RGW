// Explore the cumulative yield and heat paid at each stop during venting.
#include "bed.hpp"
using namespace eq;
int main(int argc,char** argv){
    if(argc<7) return 1;
    Data f;
    int v=std::stoi(argv[1]);
    double t=std::stod(argv[2])+273.15, rh=std::stod(argv[3]);
    double high=std::stod(argv[4])+273.15, air=std::stod(argv[5]), frac=std::stod(argv[6]);
    double cold=max(Tref,t+5);
    Temp a(f,v,t), b(f,v,high);
    double w=rh*a.sat, pc=.000420*(atm-w);
    Eq start=a.state({pc,w,atm-w-pc});
    Meter discard, out;
    Eq r=purge(a,start,air,cold,discard,frac);
    r=warm(a,r,b,out.Q);
    double E0=a.U(start);
    auto write=[&](){
        Mol n=out.out;
        double scale=1./(max(n.c,1.e-16)*MW);
        Mol er=start.n-r.n-discard.out-n;
        double de=discard.Q+out.Q-(b.U(r)-E0+enthalpy(discard.out,t)+enthalpy(n,high));
        std::cout<<r.p.c<<','<<r.p.w<<','<<r.p.i<<','<<r.p.total()<<','<<r.n.c<<','<<r.n.w
          <<','<<n.c<<','<<n.w<<','<<n.i<<','<<out.Q<<','<<n.c/(n.c+n.i+1.e-24)
          <<','<<(out.W+discard.W)*scale/3.6<<','<<(n.c?(wetWork(n,r.p.total(),cold)+discard.W)*scale/3.6:0)
          <<','<<out.Q*scale/1000<<','<<r.p.w/b.sat<<','<<out.vol<<','<<discard.out.c
          <<','<<(std::abs(er.c)+std::abs(er.w)+std::abs(er.i))<<','<<de<<'\n';
    };
    std::cout<<std::setprecision(11)
       <<"pCO2,pWater,pAir,pSum,cBed,wBed,cYield,wYield,iYield,Q,purity,Wcuts,Wlast,H,a,volume,loss,balance,dE\n";
    std::cerr<<std::setprecision(5)<<"start "<<start.n.c<<" "<<start.n.w<<", purge "<<discard.out.c<<" "<<discard.out.w
             <<" "<<discard.W<<", closed "<<r.p.c<<" "<<r.p.w<<" "<<r.p.total()<<" heat "<<out.Q<<"\n";
    for(int j=0;j<20000 && r.p.total()>.3 && r.n.c>.03;j++){
        r=draw(b,r,step(b,r,frac),cold,out);
        write();
    }
}
