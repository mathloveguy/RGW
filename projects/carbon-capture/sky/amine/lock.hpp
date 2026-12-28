#pragma once
// Set pressure lines on the laboratory grid only. Then evaluate locked choices.
#include "cycle.hpp"
using namespace eq;
struct Settings {
    std::string name;
    double L,velocity,hot,end;
    Mode mode()const{
        Mode m;
        m.depth=L; m.speed=velocity; m.target=.75;
        return m;
    }
};
const Settings control[]={{"A",.012,.072,110,3},{"B",.010,.030,105,10}};
struct Lines {double two,high,low;};

Cycle simulate(const Data& data,const Air& a,int v,const Settings& m,int N=28,
               double dt=10,double eps=.05,double tol=.0003,double kc=1.){
    Rates k; k.kc=kc;
    return run(data,v,a,m.mode(),k,m.hot+273.15,m.end,2.,N,dt,eps,tol);
}
bool good(const Cycle& c){
    auto& e=c.el;auto& u=c.ad;
    return u.peak<=338.15 && e.hot.p.total()<=250. && e.hot.p.c<=100 &&
           c.pure()>=.995 && e.product.out.c-c.err>=.745*u.fed &&
           e.product.Q>=e.sensible && u.linear>=0;
}
void select(const Data& f,const Settings& m){
    double lines[]={3,5,8,12,18,25,35,50,70,85,atm};
    double score[11][11]={};
    double single=0,ideal=0,captured=0;
    int count=0;
    for(int t:{15,20,25,30,35})for(double rh:{.2,.35,.5,.65,.8})for(int v=0;v<4;v++){
        Air air(t+273.15,rh,100.);
        double cold=max(Tref,air.t+5.);
        try {
            Cycle c=simulate(f,air,v,m);
            if(!good(c))continue;
            count++;
            captured+=c.el.product.out.c*MW;
            single+=header(c.el,cold);
            ideal+=c.el.purge.W+c.el.product.W;
            for(int i=0;i<11;i++)for(int j=0;j<=i;j++){
                double p2=i==j?0.:lines[j];
                score[i][j]+=header(c.el,cold,lines[i],p2);
            }
        }catch(Fault x){}catch(std::runtime_error& x){}
    }
    if(count<40)throw std::runtime_error("Insufficient laboratory coverage");
    Group two{single},three{single};
    for(int i=0;i<11;i++)for(int j=0;j<=i;j++){
        if(lines[j]<=m.end)continue;
        if(i==j&&score[i][j]<two.W)two={score[i][j],lines[i],0};
        if(score[i][j]<three.W)three={score[i][j],lines[i],i==j?0.:lines[j]};
    }
    std::cout<<m.name<<','<<count<<','<<two.high<<','<<three.high<<','<<three.low
        <<','<<single/(captured*3.6)<<','<<two.W/(captured*3.6)<<','
        <<three.W/(captured*3.6)<<','<<ideal/(captured*3.6)<<'\n';
}
std::array<Lines,2> settings(std::string filename="settings.csv"){
    std::array<Lines,2> z;
    std::ifstream in(filename);
    std::string line;
    std::getline(in,line);
    for(int i=0;i<2;++i){
        std::getline(in,line);
        std::replace(line.begin(),line.end(),',',' ');
        std::istringstream s(line);
        int count; std::string name;
        if(!(s>>name>>count>>z[i].two>>z[i].high>>z[i].low) || name!=control[i].name)
            throw std::runtime_error("Read settings.csv");
    }
    return z;
}
