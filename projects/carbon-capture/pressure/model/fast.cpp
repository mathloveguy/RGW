// Optional acceleration of bed.py's time march. Arrays supplied by retune.py.
#include <cmath>
#include <vector>
#include <algorithm>
static double power(double x,int n){
    double y=1;
    while(n>0){
        if(n&1) y*=x;
        x*=x;
        n/=2;
    }
    return y;
}
extern "C" int varying_feed(int cells, int ticks, int order, const double *par,
                   const double *data, const double *moles, double *work, double *profile,
                   const double *feed){
    const double Z=par[2], f=par[3], cap=par[4],
        equilibrium=par[5], reload=par[6], td=par[7], tau=par[8], dt=par[9];
    std::vector<double> start(cells,equilibrium+.12+reload),q(cells);
    for(int cycle=1;cycle<=32;++cycle){
        q=start;
        for(int j=0;j<ticks;++j){
            const double inlet=feed?feed[j]:par[0];
            const double inert=par[1]+Z*(par[0]-inlet);
            double incoming=inlet, duty=0, inert_frac=0;
            for(int i=0;i<cells;++i){
                const double *r=data+i*5;
                double mass=r[0]/moles[j], a=0,b=std::min(incoming+q[i]*mass,1.);
                for(int k=0;k<34;++k){
                    double x=(a+b)*.5;
                    double qe=cap/(1+power(r[1]*(inert/x+(1+Z)),order));
                    double dq=std::min(dt*r[3],f*(qe-q[i]));
                    if(x+dq*mass>incoming) b=x;
                    else a=x;
                }
                double out=(a+b)*.5;
                q[i]+=(incoming-out)/mass;
                if(profile){
                    duty+=(incoming-out)*moles[j]*r[2]/dt;
                    inert_frac+=r[0]/(inert+(1+Z)*out);
                }
                incoming=out;
            }
            if(profile){
                profile[3*j]=incoming;
                profile[3*j+1]=duty;
                profile[3*j+2]=inert_frac;
            }
        }
        double err=0;
        for(int i=0;i<cells;++i){
            const double limit=data[i*5+4], u=q[i]-equilibrium;
            double first=std::max(0.,std::min(td,u/limit-tau));
            double x=equilibrium+(u-first*limit)*std::exp((first-td)/tau)+reload;
            work[i]=q[i]-start[i];
            if(profile) profile[3*ticks+i]=q[i];
            err=std::max(err,std::abs(start[i]-x));
            start[i]=x;
        }
        if(err<1.e-7) return cycle;
    }
    return 0;
}

extern "C" int trajectory(int cells, int ticks, int order, const double *par,
                   const double *data, const double *moles, double *work, double *profile){
    return varying_feed(cells,ticks,order,par,data,moles,work,profile,nullptr);
}

// Preserve the original entry point and array dimensions for pressure/model/retune.py.
extern "C" int bed(int cells, int ticks, int order, const double *par,
                   const double *data, const double *moles, double *work){
    return trajectory(cells,ticks,order,par,data,moles,work,nullptr);
}
