// SPDX-License-Identifier: Apache-2.0
using System;
using I = System.Int128;

// Upper values and both affine coefficients are rounded up independently.
// Each retained line holds for every possible conditional budget law.
public static class Front {
    const long S=1L<<42;
    static long Up(long x,long y) {
        if(x<0 || y<=0) throw new ArithmeticException();
        long v=checked((long)((double)x*S/y));
        I num=(I)x*S;
        if((I)v*y<num) v=checked(v+1);
        if((I)v*y>=num && (I)(v-1)*y<num) return v;
        return checked((long)((num+y-1)/y));
    }
    static long Mix(long p,long x,long y) =>
        checked((long)(((I)p*x+(I)(S-p)*y+S-1)>>42));

    readonly struct Line {
        public readonly long A,B;
        public Line(long a,long b){A=a;B=b;}
        public long At(int j) => checked(A+B*j);
    }
    static Line Support(long[] row,int last,double target) {
        int j=Math.Clamp((int)target,0,last-1);
        long b=Math.Max(0,row[j+1]-row[j]),a=0;
        for(int i=0;i<=last;i++) a=Math.Max(a,checked(row[i]-b*i));
        return new Line(a,b);
    }

    // Balance acting against waiting with expected remaining budget K-x.
    static Line Hide(long prob,Line yes,Line no) {
        long a=Mix(prob,yes.A,no.A),b=Mix(prob,yes.B,no.B);
        return new Line(Up(a,checked(S+b)),Up(b,checked(S+b)));
    }

    // When the count is known, the waiting line has intercept
    // p*skip+(1-p)*q(j) and downward slope p*(skip-hit)+(1-p)*q.B.
    static long Known(int j,long p,long hit,long skip,Line q) {
        long a=Mix(p,skip,q.At(j));
        long b=-Mix(p,hit-skip,-q.B); // round downward, including signed inputs
        if(b<0) return Math.Max(a,checked(a-b));
        return Up(a,checked(S+b));
    }

    public static long Solve(int n,int k,int w,long c,long p,long a,long pi,int width) {
        if(n<2 || n>5000 || k<1 || k>=n || w<2 || w>n || width<2 ||
           c<0 || c>S || a<0 || a>S || p<0 || p>S || pi<0 || pi>S)
            throw new ArgumentOutOfRangeException();
        int gap=w-2;
        var cap=new Line(c,0);
        var row=new long[k+1];
        var quiet=new Line[width+1];
        var pending=new Line[width+1,gap+1];
        Array.Fill(quiet,cap);
        for(int t=0;t<=gap;t++) for(int i=0;i<=width;i++) pending[i,t]=cap;
        row[0]=c;
        for(int m=1;m<n;m++) {
            if(m<=k) row[m]=c;
            int last=Math.Min(k,m);
            for(int j=Math.Min(k,m-1);j>=1;j--) {
                long hit=row[j-1],skip=row[j];
                var pick=cap;
                long best=c;
                foreach(var q in quiet) {
                    long v=q.At(j);
                    if(v<best){best=v;pick=q;}
                }
                var uniform=new Line(0,(S+m-2)/(m-1));
                row[j]=Math.Min(c,Math.Min(Known(j,p,hit,skip,pick),Known(j,p,hit,skip,uniform)));
            }
            row[0]=0;
            // Targets choose valid lines. No probability claim uses their precision.
            for(int i=0;i<=width;i++) {
                double rate=(double)c/S;
                double x=i==width ? k-(n-m)*rate :
                         i<width/2 ? m*rate*(1-0.035*(width/2-i)) : m*rate+1.1*(i-width/2);
                var h=pending[i,gap];
                for(int t=gap;t>=1;t--)
                    pending[i,t]=m==1 ? new Line(0,S) : Hide(p,pending[i,t-1],quiet[i]);
                pending[i,0]=Support(row,last,x);
                if(m==1) {quiet[i]=new Line(0,S);continue;}
                var next=Hide(a,h,quiet[i]);
                quiet[i]=next.A+next.B*Math.Max(0,x)<c ? next : cap;
            }
        }
        long result=c;
        foreach(var q in quiet)
            result=Math.Min(result,Known(k,pi,row[k-1],row[k],q));
        return result;
    }
}
