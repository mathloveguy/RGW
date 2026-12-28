#pragma once
#include <array>
#ifdef PINCH_AIR
#include <iostream>
#include <iomanip>
#endif
#include <cmath>
#include <ostream>
#include <algorithm>
#include <stdexcept>
// Energy in kJ per dry kg. Power per 10 g is given in W. Time in seconds.
struct Buffer {
    static constexpr std::array<double,4> grade={323.15,338.15,353.15,368.15};
    static constexpr double size=30.,eff=.90;
    std::array<double,4> level{};
    double installed;
#ifdef PINCH_AIR
    // On the final accepted trajectory, relax sinks downward and sources upward.
    std::array<double,171> need{},donor{},bill{};
    std::array<std::array<double,61>,171> bands{};
#endif
#ifdef LIGHT_SKIN
    double cap55=0,cap65=0,cap64=0,degreeSeconds=0;
#endif
    double added=0,used=0,leaked=0,base=0,bought=0,highest=0;
    explicit Buffer(double g):installed(g){}
    double total()const{return level[0]+level[1]+level[2]+level[3];}
    void age(double t){
        if(t<0)throw std::runtime_error("clock reversal");
        const double fraction=-std::expm1(std::log(.95)*t/3600.);
        for(double &v:level){leaked+=v*fraction;v*=1.-fraction;}
    }
    void step(double T,double room,double heat,double dt){
        age(dt);
#ifdef LIGHT_SKIN
        degreeSeconds+=std::max(T-room,0.)*dt;
#endif
        const double surface=T+10.*heat/(dt*installed);
#ifdef PINCH_AIR
        if(installed==1.2 && heat!=0.){
            double c=surface-273.15;
            int j=(int)(heat>0.?std::floor(c):std::ceil(c))+20;
            if(j<0||j>=171)throw std::runtime_error("heat outside ledger");
            if(heat>0.){
                need[j]+=heat;
                double cost=4.*std::max(.20,(1.-(room-5.)/surface)/.60)+75.*210.68/7884.;
                bill[j]+=std::min(4.,cost)*heat;
                bands[j][(int)std::floor(50.*std::min(4.,cost))-140]+=heat;
            }else donor[j]-=heat;
        }
#endif
        if(heat>0.){
            double duty=heat;
            for(int i=0;i<4;++i){
                if(grade[i]<surface+3.)continue;
                const double q=std::min(level[i],duty);
                level[i]-=q;duty-=q;used+=q;
            }
            double e=std::clamp(2.*(1.-(room-5.)/surface),0.,1.);
#ifdef LIGHT_SKIN
            cap55+=std::max(.20,e)*heat;
            cap65+=std::max(.20,e*.50/.60)*heat;
            cap64+=std::max(.25,e*.50/.60)*heat;
#endif
            base+=e*heat;bought+=e*duty;
        }else{
            // Maximum charging rate 10 W per 10 g. Do not divert more than removed.
            double free=std::min(-heat,dt);
            for(int i=3;i>=0;--i){
                if(grade[i]+3.>surface)continue;
                const double q=std::min(free,std::max(0.,size-level[i])/eff);
                level[i]+=eff*q;free-=q;added+=q;
            }
        }
        highest=std::max(highest,total());
    }
    void print(std::ostream& out)const{
#ifdef PINCH_AIR
        if(installed==1.2){
            std::cerr<<std::setprecision(14)<<"celsius,need,donor,priced";
            for(int k=140;k<=200;++k)std::cerr<<",v"<<k;
            std::cerr<<'\n';
            for(int j=0;j<171;++j)
                if(need[j]>0||donor[j]>0){
                    std::cerr<<j-20<<','<<need[j]<<','<<donor[j]<<','<<bill[j];
                    for(double x:bands[j])std::cerr<<','<<x;
                    std::cerr<<'\n';
                }
        }
#endif
        const double err=eff*added-used-leaked-total();
        if(std::abs(err)>1.e-4||highest>120.0001||bought>base+1.e-6)
            throw std::runtime_error("store energy balance");
        out<<','<<base<<','<<bought<<','<<added<<','<<used<<','<<leaked<<','<<total()<<','<<highest<<','<<err;
    }
};
struct StoreBank {
    Buffer s[3]={Buffer(.3),Buffer(.6),Buffer(1.2)};
    void age(double t){for(auto& x:s)x.age(t);}
    void add(double T,double room,double heat,double dt){for(auto& x:s)x.step(T,room,heat,dt);}
    void print(std::ostream& out)const{
        for(const auto& x:s)x.print(out);
#ifdef LIGHT_SKIN
        out<<','<<s[2].cap55<<','<<s[2].cap65<<','<<s[2].cap64<<','<<s[2].degreeSeconds;
#endif
    }
    static void header(std::ostream& out){
        for(auto i:{"03","06","12"})
            for(auto k:{"track","paid","input","used","leak","stock","peak","gap"})out<<','<<k<<i;
#ifdef LIGHT_SKIN
        out<<",cap55,cap65,cap64,degreeSeconds";
#endif
    }
};
