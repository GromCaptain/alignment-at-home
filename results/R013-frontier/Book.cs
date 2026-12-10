// SPDX-License-Identifier: Apache-2.0
using System;

// Optional in-memory reconstruction of the current block. No trace goes to disk.
public sealed class Book {
    readonly long[][] actions;
    readonly int size;
    long[] first;
    public readonly long Value;
    public Book(int n,int k,int w,long c,long p,long a,long pi,int limit) {
        size=n-k+1;
        actions=new long[2*(k+1)*size][];
        Value=Quiet.Solve(n,k,w,c,p,a,pi,limit,Save);
    }
    void Save(int j,int u,int state,long v,long x,int d,long[] f,long y,long z) {
        long[] entry;
        if(d==0) entry=new long[]{v,x};
        else {
            entry=new long[d+3];
            entry[0]=v;entry[1]=y;entry[2]=z;
            Array.Copy(f,1,entry,3,d);
        }
        if(state<0) first=entry;
        else actions[2*(j*size+u)+state]=entry;
    }
    public string Get(int j,int u,int state) =>
        string.Join(" ",state<0 ? first : actions[2*(j*size+u)+state]);
}
