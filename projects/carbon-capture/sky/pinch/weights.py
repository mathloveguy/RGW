"""Search for a useful set of heat prices by linear programming. Verify separately."""
from certificate import inputs,optpath,save
from scipy.optimize import linprog
import numpy as np
def schedule(data,a,limit):
    fixed,demand,bed,edges=data
    n=132
    m=n+len(demand)+1
    goal=np.zeros(m)
    for t,q in bed:
        if t>=a:goal[t-a]+=q
    G=[];rhs=[]
    def row():
        G.append(np.zeros(m));rhs.append(0.)
        return G[-1]
    for i in range(n-1):
        r=row();r[i]=1;r[i+1]=-1
    bounds=[(0.,4.)]*n
    for j,(t,c,q) in enumerate(demand):
        r=row();r[n+j]=1.;r[t]=-1.
        bounds.append((0.,c));goal[n+j]=-q
    bounds.append((None,None));goal[-1]=-1.
    price=dict.fromkeys(range(n),0.)
    for it in range(75):
        _,w,path,x=optpath(edges,price,a,limit)
        r=row();r[-1]=1;rhs[-1]=4*w
        for t,q in x:
            if t>=a:r[t-a]+=q
        sol=linprog(goal,A_ub=G,b_ub=rhs,bounds=bounds,method='highs')
        if not sol.success:raise ValueError(sol.message)
        price={j:round(max(0.,min(4.,max(sol.x[:j+1]))),7) for j in range(n)}
        if optpath(edges,price,a,limit)[0]>=sol.x[-1]-1.e-4:break
    for j,t in price.items():yield dict(approach=a,stage_limit=limit,C=j,weight=t)
if __name__=='__main__':
    data=inputs()
    save('weights.csv',[r for a in (0,3,6) for cap in (1000,150) for r in schedule(data,a,cap)])
