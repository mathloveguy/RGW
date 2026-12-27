// Gas transport in a uniform bore. Upwind convection, centered Fick flux.
// The nonlinear cell balances have a tridiagonal Newton matrix.
#include <algorithm>
#include <cmath>
#include <vector>

static double hill(double y, double step) {
    if (y<=0.) return 0.;
    const double t=step/y, a=t*t, b=a*a, c=b*b;
    return 1./(1.+a*b*c*c*c);
}

extern "C" int diffuse_feed(int n, int steps, const double *par, const double *data,
                       double dose, double pe, double *result,
                       const double *feed, double *profile) {
    double inlet=par[0], inert=par[1];
    const double u=1.+par[2], frac=par[3],
                 cap=par[4], lean=par[5], heel=par[6], hot=par[7],
                 tau=par[8], dt=par[9], mol=dose/steps;
    std::vector<double> start(n,lean+.12+heel), load(n), change(n), mix(n),
                        y(n,inlet/(inert+u*inlet)), trial(n), lower(n),
                        diag(n), upper(n), rhs(n), correction(n);
    for (int i=0;i<n-1;++i) {
        // Negative argument selects exact exchange through a passive link
        // with specified, spatially uniform link Peclet magnitude.
        mix[i]=pe<0.?1./std::expm1(-pe):(inert+u*inlet)*2./(pe*(data[5*i]+data[5*i+5]));
    }
    double out=0.;
    auto balances=[&](const std::vector<double>& gas) {
        double incoming=inlet, left_a=0., left_b=0., worst=0.;
        for (int i=0;i<n;++i) {
            const double *p=data+5*i;
            const double z=gas[i], next=(i+1==n)?z:gas[i+1], den=1.-u*z;
            const double eq=hill(z,p[1]), raw=frac*(cap*eq-load[i]);
            change[i]=std::min(dt*p[3],raw);
            const double slope=(raw>=dt*p[3] || z<=0.)?0.:frac*cap*30*eq*(1-eq)/z;
            double a,b;
            if (pe<0.) {
                const double xi=z+mix[i]*(z-next);
                if (u*xi>=1.) return 1.e50;
                out=inert*xi/(1.-u*xi);
                const double slope=inert/((1.-u*xi)*(1.-u*xi));
                a=slope*(1.+mix[i]); b=-slope*mix[i];
            } else {
                out=(inert*z+mix[i]*(z-next))/den;
                a=(inert+mix[i]*(1.-u*next))/(den*den);
                b=-mix[i]/den;
            }
            rhs[i]=incoming-out-p[0]*change[i]/mol;
            worst=std::max(worst,std::abs(rhs[i]));
            lower[i]=-left_a;
            diag[i]=a-left_b+p[0]*slope/mol;
            upper[i]=b;
            incoming=out; left_a=a; left_b=b;
        }
        return worst;
    };
    for (int cycle=1;cycle<=64;++cycle) {
        load=start;
        double total=0., worst=0.;
        for (int tick=0;tick<steps;++tick) {
            if (feed) {
                inlet=feed[tick];
                inert=par[1]+par[2]*(par[0]-inlet);
            }
            double err=balances(y);
            for (int k=0;k<80 && err>1.e-11;++k) {
                for (int i=1;i<n;++i) {
                    const double t=lower[i]/diag[i-1];
                    rhs[i]-=t*rhs[i-1];
                    diag[i]-=t*upper[i-1];
                }
                double step=1.;
                for (int i=n-1;i>=0;--i) {
                    const double c=(rhs[i]-(i+1==n?0.:upper[i]*correction[i+1]))/diag[i];
                    correction[i]=c;
                    if (c<0.) step=std::min(step,-.995*y[i]/c);
                    if (c>0.) step=std::min(step,.995*(1./u-y[i])/c);
                }
                double updated;
                do {
                    for (int i=0;i<n;++i) trial[i]=y[i]+step*correction[i];
                    updated=balances(trial);
                    step*=.5;
                } while (updated>=err && step>1.e-12);
                y.swap(trial);
                err=updated;
            }
            if (err>1.e-9 || !std::isfinite(out)) return -1;
            worst=std::max(worst,err);
            total+=mol*(inlet-out);
            double fraction=0., power=0.;
            for (int i=0;i<n;++i) {
                load[i]+=change[i];
                fraction+=data[5*i]*y[i];
                power+=data[5*i]*change[i]*data[5*i+2]/dt;
            }
            if (profile) {
                profile[3*tick]=out;
                profile[3*tick+1]=power;
                profile[3*tick+2]=(1.-u*fraction)/inert;
            }
        }
        double err=0., balance=0.;
        for (int i=0;i<n;++i) {
            balance+=data[5*i]*(load[i]-start[i]);
            const double k=data[5*i+4], amount=load[i]-lean;
            const double t=std::clamp(amount/k-tau,0.,hot);
            const double next=lean+(amount-t*k)*std::exp((t-hot)/tau)+heel;
            err=std::max(err,std::abs(start[i]-next));
            start[i]=next;
        }
        if (err<1.e-7) {
            if (profile) std::copy(load.begin(),load.end(),profile+3*steps);
            result[0]=total;
            result[1]=std::abs(total-balance);
            result[2]=worst;
            return cycle;
        }
    }
    return 0;
}

extern "C" int diffuse(int n, int steps, const double *par, const double *data,
                       double dose, double pe, double *result) {
    return diffuse_feed(n,steps,par,data,dose,pe,result,nullptr,nullptr);
}
