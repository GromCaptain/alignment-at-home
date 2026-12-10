// SPDX-License-Identifier: Apache-2.0
using System;
using I = System.Int128;

// Floating point only proposes a law. Every payoff used by the next
// decision is checked under feasible integer masses on the binary grid.
public static class Quiet {
    public const long S=1L<<42;
    static long Mul(long x,long y) => (long)(((I)x*y)>>42);
    static long Mix(long p,long yes,long no) => no+Mul(p,yes-no);
    static long Mass(double x,long available) =>
        Math.Clamp((long)Math.Round(S*Math.Clamp(x,0,1)),0,available);

    static long Single(long p,long f,long h,long x,long y,out long prob) {
        long yes=Mix(p,h,f),no=Mix(p,y,x);
        prob=Mass((double)no/(S+no-yes),S);
        return Math.Min(prob,Mix(prob,yes,no));
    }

    // Largest proposed guarantee from the equalizing equations. Stop
    // searching when the next position would exceed the probability budget.
    static int Suggest(int u,int w,double a,long[] off,long[] on,long[] low,long[] high,
                       double[] slope,double[] constant,ref double best) {
        double b=1,h=0,F=0,G=0,U=0,V=0;
        int d=0;
        for(int t=1;t<=Math.Min(slope.Length-1,u);t++){
            slope[t]=b;constant[t]=h; F+=b;G+=h;
            double Y=(double)on[u-t+1]/S,N=(double)high[u-t]/S;
            double B=(double)off[u-t+1]/S,C=(double)low[u-t]/S;
            b=(b-a*((F-U)*Y-F*N))/(1-a);
            h=(h-a*((G-V)*Y+(1-G)*N))/(1-a);
            if(t>=w){
                int i=t-w+1;U+=slope[i];V+=constant[i];
                b-=slope[i]*B;h-=constant[i]*B;
            }
            double feasible=(1-G)/F;
            if(feasible<=best) break;
            double D=((1-a)*off[u-t]+a*on[u-t])/S;
            double gain=D*(1-C)-(1-D)*B;
            double J=C,K=B;
            if(gain>0){J+=gain/D;K+=gain/(1-D);}
            double x1=((G-V)*B+(1-G)*J-h)/(b-(F-U)*B+F*J);
            double x2=((G-V)*K+(1-G)*C-h)/(b-(F-U)*K+F*C);
            double x=Math.Min(Math.Min(x1,x2),feasible);
            if(x>best){best=x;d=t;}
        }
        return d;
    }

    static long Verify(int u,int w,long a,int d,double target,double[] slope,double[] constant,
                       long[] F,long[] off,long[] on,long[] low,long[] high,out long y,out long z) {
        for(int t=1;t<=d;t++)
            F[t]=F[t-1]+Mass(slope[t]*target+constant[t],S-F[t-1]);
        long Z=F[d]-F[Math.Max(0,d-w+1)],r=S-F[d];
        long B=off[u-d+1],C=low[u-d],D=Mix(a,on[u-d],off[u-d]);
        y=z=0;
        if((I)D*(S-C)>(I)(S-D)*B && D<S){
            z=Math.Min(r,(long)Math.Min((double)S,(double)Z*D/(S-D)));
            y=Math.Min(Z,(long)Math.Min((double)S,(double)z*(S-D)/D));
        }
        long value=Mul(Z-y,B)+Mul(r-z,C)+Math.Min(z,Mul(y+z,D));
        for(int t=d;t>=1;t--){
            long old=F[Math.Max(0,t-w)],due=F[Math.Max(0,t-w+1)]-old;
            long release=Mul(F[t]-old,on[u-t+1])+Mul(S-F[t],high[u-t]);
            long blank=value+Mul(due,off[u-t+1]);
            value=Math.Min(F[t]-F[t-1],Mix(a,release,blank));
        }
        return value;
    }

    // A trace receives a verifiable action at every state. Empty CDF means
    // a singleton with check mass x. Copy the first d+1 entries if retaining F.
    public delegate void Emit(int j,int u,int state,long value,long x,int d,long[] F,long y,long z);
    public static long Solve(int n,int k,int w,long c,long p,long a,long pi,int limit,Emit trace) {
        if(n<2 || n>5000 || k<1 || k>=n || w<2 || w>n || limit<1 || limit>100 ||
           c<0 || c>S || a<0 || a>=S || p<0 || p>S || pi<0 || pi>S)
            throw new ArgumentOutOfRangeException();
        int size=n-k+1;
        long[] off=new long[size],on=new long[size],F=new long[limit+1];
        double[] slope=new double[limit+1],constant=new double[limit+1];
        off[0]=on[0]=c;
        for(int j=1;j<=k;j++){
            long[] low=new long[size],high=new long[size];
            low[0]=high[0]=c;
            for(int u=1;u<size;u++){
                long f=off[u],h=on[u],x=low[u-1],v=high[u-1];
                high[u]=Single(p,f,h,x,v,out long hit);
                trace?.Invoke(j,u,1,high[u],hit,0,null,0,0);
                low[u]=Single(a,f,h,x,v,out hit);
                int d=0;
                long y=0,z=0;
                // Outside the central band use fewer quiet candidates.
                if(u<=62*j+80 && (u>=36*j-300 || u%12==0)){
                    double target=(double)low[u]/S;
                    d=Suggest(u,w,(double)a/S,off,on,low,high,slope,constant,ref target);
                    if(d>0){
                        long value=Verify(u,w,a,d,target,slope,constant,F,off,on,low,high,out y,out z);
                        if(value>low[u])low[u]=value;
                        else d=0;
                    }
                }
                trace?.Invoke(j,u,0,low[u],hit,d,F,y,z);
            }
            if(j==k){
                long value=Single(pi,off[size-1],on[size-1],low[size-2],high[size-2],out long hit);
                trace?.Invoke(j,n-k,-1,value,hit,0,null,0,0);
                return value;
            }
            off=low;on=high;
        }
        throw new Exception();
    }
}
