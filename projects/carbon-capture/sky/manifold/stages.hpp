#pragma once
#include <array>
#include <cmath>
#include <ostream>
#include <stdexcept>
// Per dry kg, energy kJ and gas volume m3 at each actual inlet. No device I/O.
struct Train {
    double total=0,low=0,high=0,lowpeak=0,highpeak=0,Tmax=0,liquid=0,wat=0;
    void leg(eq::Mol& x,double p,double end,double T,double sat,int n,double& V,double& peak,double dt){
        double beta=std::log(end/p)/n;
        double ratio=std::exp(beta);
        const double dry=x.c+x.i;
        for(int k=0;k<n;++k){
            if(p>sat){
                double w=std::min(x.w,dry*sat/(p-sat));
                liquid+=x.w-w;x.w=w;
            }
            if(!k){
                double volume=x.total()*eq::R*T/p;
                V+=volume;peak=std::max(peak,volume/dt*600.);
            }
            double cp=.040*x.c+.034*x.w+.029*x.i;
            double rise=T*std::expm1(beta*eq::R*x.total()/cp)/.72;
            total+=cp*rise/.92;
            Tmax=std::max(Tmax,T+rise-273.15);
            p*=ratio;
        }
    }
};
struct TrainBook {
    std::array<Train,4> train{};
    double base=0.;
    void add(eq::Mol x,double line,double main,double T,double dt,bool single){
        base+=eq::wetWork(x,line,T);
        for(int i=0;i<4;++i){
            int n=(i==1?6:4);
            double p=line-(i>=2?.20:0.),q=main-(i>=2?.20:0.);
            double t=T+(i==3?5.:0.);
            Train& r=train[i];
            double sat=eq::psat(t);
            if(p<=0.||p>q||q>=eq::atm)throw std::runtime_error("pressure order");
            eq::Mol m=x;
            r.wat+=m.w;
            if(p<q)r.leg(m,p,q,t,sat,n/2,r.low,r.lowpeak,dt);
            r.leg(m,q,eq::atm,t,sat,single?n:n/2,r.high,r.highpeak,dt);
        }
    }
    static void header(std::ostream& out){
        out<<",base_wet";
        for(auto name:{"four","six","loss","warm"})
            for(auto k:{"energy","low","high","lowpeak","highpeak","Tmax","liquid","wet"})
                out<<','<<name<<'_'<<k;
    }
    void print(std::ostream& out)const{
        out<<','<<base;
        for(auto& e:train)out<<','<<e.total<<','<<e.low<<','<<e.high<<','<<e.lowpeak
                             <<','<<e.highpeak<<','<<e.Tmax<<','<<e.liquid<<','<<e.wat;
    }
};
