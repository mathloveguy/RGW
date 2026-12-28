#pragma once
// Run successive days with changing intake conditions. Credit only repeatable
// atmospheric carbon after lean carryover. Use the prior weather-hour for
// each 10 s interval, with no interpolation between successive reports.
#include "stages.hpp"
#include <map>
#include <numeric>
constexpr int nh=8784;
constexpr int stepSeconds=10;
constexpr int slots=3600/stepSeconds;
constexpr int nz=28;
struct Hour {
    double c=0,a=0,p=0;
    bool eligible(bool core)const{
        return core ? c>=15.&&c<=35.&&a>=.2&&a<=.80
                    : c>=5.&&c<=45.&&a>=.05&&a<=.95;
    }
    Air air()const{return Air(c+273.15,a,p);}
};
using History=std::array<Hour,nh>;
Roll traverse(const History& z,int start,bool core,const Data& f,int v,
              const Settings& m,double c0,double w0,double aim,Rates k=Rates{},int law=0){
    std::array<Bulk,nz> bed;
    double ti=z[start/slots].c+273.15;
    for(auto& q:bed)q={c0,w0,ti};
    Roll r,best;
    r.peak=ti;
    double gain=0,water=0,cbest=-100;
    double factor=law==2?.65:(law==1?.5:1.);
    double total=0,removed=0;
    for(int i=0;i<6*slots;i++){
        int h=(start+i)/slots;
        if(h>=nh||!z[h].eligible(core))break;
        Air a=z[h].air();
        double vel=m.velocity*factor, vol=vel*stepSeconds/(476.*m.L);
        double F=a.pi*vol/(R*a.t),cin=a.pc*vol/(R*a.t),win=a.pw*vol/(R*a.t);
        Parcel g{a.pc,a.pw,a.t};
        double c=0,w=0;
        for(auto& u:bed){
            g=update(f,v,u,g,a.p,F*nz,stepSeconds,k,r.peakRh,r.iters);
            c+=u.c;w+=u.w;r.peak=max(r.peak,u.t);
        }
        double fi=F/(a.p-g.pc-g.pw);
        double captured=cin-fi*g.pc;
        gain+=captured;water+=win-fi*g.pw;
        r.fed+=cin;
        r.air+=vol;
        r.W+=vol*(ergun(a,vel,m.L)+10.)/700.;
        r.steps=i+1;
        r.h=double(r.steps)/slots;
        r.c=c/nz; r.w=w/nz;
        r.balance=r.c-c0-gain; r.balanceW=r.w-w0-water;
        r.frac=gain/r.fed;
        r.last=captured/cin;
        // Adjust only after a full minute. Keep gas integration at 10 s.
        if(law==2){
            total+=cin; removed+=captured;
            if((i+1)*stepSeconds%60==0){
                double error=removed/total-(aim+.05);
                factor=std::clamp(factor*std::clamp(exp(.5*error),.8,1.15),.30,1.);
                total=removed=0;
            }
        }
        cbest=max(cbest,r.frac);
        if(r.frac>=aim)best=r;
        if(i*stepSeconds>=90 && best.steps>0 && r.frac<aim && r.last<aim-.005)break;
        if(i*stepSeconds>=1200 && cbest<aim && r.last<aim && r.frac>r.last) break;
    }
    if(best.steps<slots/4)throw Fault{5};
    if(best.w>=13.75||best.peak>338.15)throw Fault{15};
    return best;
}
