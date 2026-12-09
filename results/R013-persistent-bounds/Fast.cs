// SPDX-License-Identifier: Apache-2.0
// Optional integer replay of the Python recurrences. Benchmark sizes only.
using System;
using I = System.Int128;
public static class Fast {
    const long D=1000000000000L, L=10000000000L;
    static long Up(I x,I y) => checked((long)((x+y-1)/y));

    public static long Upper(long c,long p,long a,long first,long bridge,int n,int k,int gap) {
        checked {
            long[] row=new long[k+1], H=new long[n+gap+1], G=new long[n+gap+1];
            Array.Fill(H,c);
            row[0]=c;
            long A=c,B=0,e=D-p;
            for(int m=1;m<n;m++) {
                if(m<=k) row[m]=c;
                for(int j=Math.Min(k,m-1);j>0;j--) {
                    long yes=row[j-1],no=row[j],h=m-1;
                    if(yes>no) throw new Exception("order");
                    I den=(I)D*D+(I)p*(no-yes), z=(I)p*no;
                    long v=Up(D*(z+(I)e*c),den);
                    if(j*D-v<h*c)
                        v=Math.Min(v,Up(D*(h*z+(I)e*j*D),h*den+(I)e*D));
                    if((I)(A+B*j-c)*D<(I)B*v)
                        v=Math.Min(v,Up(D*(z+(I)e*(A+B*j)),den+(I)e*B));
                    row[j]=Math.Min(c,v);
                }
                row[0]=0;
                long target=k*D-(n-m)*c;
                int last=Math.Min(k,m), t=Math.Min(last-1,Math.Max(0,(int)(target/D)));
                long g=Math.Max(0,row[t+1]-row[t]),f=0;
                for(int i=0;i<=last;i++) f=Math.Max(f,row[i]-g*i);
                long b=Up((I)g*D,D+gap*g),v0=Up((I)f*D,D+gap*g);
                H[m+gap]=Up((I)bridge*v0+(I)(D-bridge)*c,D);
                G[m+gap]=Up((I)bridge*b,D);
                if(m==1) { A=0; B=D; continue; }
                I slope=(I)a*G[m-1]+(I)(D-a)*B,den2=(I)D*D+slope;
                A=Up(D*((I)a*H[m-1]+(I)(D-a)*A),den2);
                B=Up(D*slope,den2);
                if((I)A*D+(I)B*Math.Max(0,target)>=(I)c*D) { A=c; B=0; }
            }
            I num=(I)first*row[k]+(I)(D-first)*(A+B*k);
            I bottom=(I)D*D+(I)first*(row[k]-row[k-1])+(I)(D-first)*B;
            return Math.Min(c,Up(D*num,bottom));
        }
    }

    // Input consists of a,b,c,n,k,number of laws and, for each law,
    // a cap, length, then off and on weights indexed by skips earned.
    public static long Lower(long[] input) {
        checked {
            long a=input[0],b=input[1],c=input[2];
            if(c>900000000) throw new ArgumentOutOfRangeException("c","Use Python above 0.09");
            int n=(int)input[3],k=(int)input[4],size=n-k+1,count=(int)input[5];
            long[] off=new long[size],on=new long[size];
            off[0]=on[0]=c;
            for(int j=1;j<=k;j++) {
                long[] low=new long[size],high=new long[size];
                int pos=6;
                for(int t=0;t<count;t++) {
                    long cap=Math.Min(c,input[pos++]);
                    int len=(int)input[pos++];
                    long[] sums=new long[size];
                    foreach(long[] prev in new[]{off,on}) {
                        long[] padded=new long[size+len];
                        Array.Fill(padded,cap,0,len);
                        for(int u=0;u<size;u++) padded[len+u]=Math.Min(cap,prev[u]);
                        for(int i=0;i<len;i++) {
                            long wt=input[pos++];
                            if(wt==0) continue;
                            for(int u=1;u<size;u++) sums[u]+=wt*padded[len+u-i];
                        }
                    }
                    for(int u=1;u<size;u++) low[u]=Math.Max(low[u],sums[u]/L);
                }
                long x=c,y=c;
                low[0]=high[0]=c;
                for(int u=1;u<size;u++) {
                    long f=off[u],h=on[u];
                    long ca=((L-a)*f+a*h)/L,cb=((L-b)*f+b*h)/L;
                    long sa=((L-a)*x+a*y)/L,sb=((L-b)*x+b*y)/L;
                    x=low[u]=Math.Max(low[u],sa*L/(L+sa-ca));
                    y=high[u]=Math.Min(x,sb*L/(L+sb-cb));
                }
                if(j==k) {
                    long hit=(97*off[size-1]+3*on[size-1])/100;
                    long skip=(97*low[size-2]+3*high[size-2])/100;
                    return skip*L/(L+skip-hit);
                }
                off=low; on=high;
            }
            throw new Exception("empty budget");
        }
    }
}
