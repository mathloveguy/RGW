// Total Lagrangian 27-node isoparametric bricks with full integration.
// Standard C++17. The host groups elements by width strip, not by material.
#include <algorithm>
#include <cmath>
#include <cstdint>

extern "C" int state(
    int count, int nnode, int materials, const int32_t *index, const int32_t *rule,
    const double *grad, const double *volume, double E, double nu,
    const double *u, double *out, double *k, int tangent, double *diag)
{
    if (count < 1 || nnode < 1 || E <= 0 || nu <= -1 || nu >= .5) return 1;
    const double mu = E / (2 * (1 + nu));
    const double la = E * nu / ((1 + nu)*(1-2*nu));
    const int n = 3*nnode;
    diag[0] = 0.;
    diag[1] = 1.e30;
    diag[2] = 0.;
    for (int e=0;e<count;++e) {
        const int32_t *ix=index+e*27;
        if (rule[e] < 0 || rule[e] >= materials) return 2;
        for (int a=0;a<27;++a) if(ix[a]<-1 || ix[a]>=nnode) return 3;
        for (int q=0;q<27;++q) {
            const int id=rule[e]*27+q;
            const double *g=grad+81*id;
            const double dv=volume[id];
            double F[3][3]={}, S[3][3]={}, B[3][3]={};
            for (int i=0;i<3;++i) F[i][i]=1.;
            for (int a=0;a<27;++a) if (ix[a]>=0)
                for (int i=0;i<3;++i) for(int j=0;j<3;++j)
                    F[i][j]+=u[ix[a]*3+i]*g[3*a+j];
            double tr=0., sq=0.;
            for (int i=0;i<3;++i) for (int j=0;j<3;++j) {
                double h=0.;
                for (int m=0;m<3;++m) {
                    h+=F[m][i]*F[m][j];
                    B[i][j]+=F[i][m]*F[j][m];
                }
                const double strain=.5*(h-(i==j));
                if (i==j) tr+=strain;
                sq+=strain*strain;
                S[i][j]=2*mu*strain;
            }
            for (int i=0;i<3;++i) S[i][i]+=la*tr;
            const double det=F[0][0]*(F[1][1]*F[2][2]-F[1][2]*F[2][1])
                            -F[0][1]*(F[1][0]*F[2][2]-F[1][2]*F[2][0])
                            +F[0][2]*(F[1][0]*F[2][1]-F[1][1]*F[2][0]);
            diag[0]+=dv*(mu*sq+.5*la*tr*tr);
            diag[1]=std::min(diag[1],det);
            diag[2]=std::max(diag[2],std::sqrt(sq));
            double r[27][3]={}, s[27][3]={};
            for (int a=0;a<27;++a) if (ix[a]>=0) {
                for (int i=0;i<3;++i) for(int j=0;j<3;++j) {
                    r[a][i]+=F[i][j]*g[3*a+j];
                    s[a][i]+=S[i][j]*g[3*a+j];
                }
                for (int i=0;i<3;++i) for(int j=0;j<3;++j)
                    out[ix[a]*3+i]+=dv*F[i][j]*s[a][j];
            }
            if (!tangent) continue;
            for (int a=0;a<27;++a) if (ix[a]>=0)
                for (int b=0;b<=a;++b) if (ix[b]>=0) {
                    double ab=0.,stress=0.;
                    for (int j=0;j<3;++j) {
                        ab+=g[3*a+j]*g[3*b+j];
                        stress+=s[a][j]*g[3*b+j];
                    }
                    for (int i=0;i<3;++i) for (int j=0;j<3;++j) {
                        const double z=dv*((i==j ? stress : 0.)
                            +la*r[a][i]*r[b][j]
                            +mu*(r[b][i]*r[a][j]+ab*B[i][j]));
                        int ai=3*ix[a]+i, bj=3*ix[b]+j;
                        k[ai*n+bj]+=z;
                        if (b!=a) k[bj*n+ai]+=z;
                    }
                }
        }
    }
    return 0;
}
