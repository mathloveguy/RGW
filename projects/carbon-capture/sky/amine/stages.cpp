#include "stages.hpp"
int main(){
    Data data;
    auto l=settings();
    std::cout<<std::setprecision(10)
       <<"design,v,T,a,mid,p1,fault,split,count,error,peak_C,pmax,hot_pC,hours,Y,molW,recovery,dry,"
       "Y_mid,molW_mid,heat_gross,heat_hold,heat_mid,fan,purge,one,two,three,variable,"
       "ext1,ext2,ext3,high1,high2,high3,pinch3,water_left,carbon_left,volume\n";
    int d,v; double T,rh,mid,p1;
    while(std::cin>>d>>v>>T>>rh>>mid>>p1){
        Air a(T+273.15,rh,100.);
        double cold=max(Tref,a.t+5.);
        auto m=control[d];
        std::cout<<m.name<<','<<v<<','<<T<<','<<rh<<','<<mid<<','<<p1<<',';
        try{
            Double x=cycle2(data,a,v,m,mid,p1);
            const auto& r=x.ad;
            const auto& b=x.first;
            const auto& e=x.last;
            auto g1=collect(x,m,mid,l[d],1),g2=collect(x,m,mid,l[d],2),
                 g3=collect(x,m,mid,l[d],3);
            auto q=match(data,v,x,g1,T,mid,m.hot,8.,cold-273.15);
            auto j=match(data,v,x,g2,T,mid,m.hot,8.,cold-273.15);
            auto h=match(data,v,x,g3,T,mid,m.hot,8.,cold-273.15);
            double p=b.purge.W+e.purge.W;
            double y=x.out().c;
            int status=0;
            double pmax=max(b.hot.p.total(),e.hot.p.total());
            if(r.peak>338.15 || pmax>250. || max(b.hot.p.c,e.hot.p.c)>100. ||
               x.purity()<.995 || y-x.err<.745*r.fed)status=12;
            std::cout<<status<<','<<x.split<<','<<x.count<<','<<x.err<<','<<r.peak-273.15<<','
                <<pmax<<','<<e.hot.p.c<<','<<r.h<<','<<y<<','<<x.out().w<<','<<y/r.fed<<','
                <<x.purity()<<','<<b.product.out.c<<','<<b.product.out.w<<','<<x.gross()<<','
                <<e.product.Q-e.heatup<<','<<b.product.Q-b.heatup<<','<<r.W<<','<<p
                <<','<<p+work(g1,cold)<<','<<p+work(g2,cold)<<','<<p+work(g3,cold)
                <<','<<p+b.product.W+e.product.W<<','<<q.ext<<','<<j.ext<<','<<h.ext
                <<','<<q.high<<','<<j.high<<','<<h.high<<','<<h.pinch
                <<','<<e.end.n.w<<','<<e.end.n.c<<','<<b.product.vol+e.product.vol<<'\n';
        }catch(Fault x){std::cout<<x.type<<'\n';}
        catch(std::exception& e){std::cout<<"11\n";}
    }
    return 0;
}
