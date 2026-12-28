#pragma once
#include "../relay/unload.hpp"
// Restrict all vapor after throttling, prior to collecting any condensate.
// cap is mol per dry kg for a step. It is an operating constraint only.
inline Draw choke(const Temp& b,const State& u,double alpha,Draw d,double cap){
    auto flow=[](const Draw& z){return z.lambda*z.next.p.total();};
    if(flow(d)<=cap)return d;
    double left=0.,right=d.lambda;
    for(int j=0;j<40;++j){
        const double p=d.next.p.total();
        double excess=flow(d)-cap;
        if(std::abs(excess)<=1.e-11)return d;
        if(excess>0.)right=d.lambda;else left=d.lambda;
        double dp=p+d.slope*d.lambda;
        double x=d.lambda-excess/dp;
        if(!(x>left&&x<right))x=.5*(left+right);
        d=at(b,u,alpha,x,d.next.p);
    }
    throw Fault{47};
}
