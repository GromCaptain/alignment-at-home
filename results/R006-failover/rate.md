# Static recovery advice with separate error caps

[Meaning and numerical bounds](coding.md) · [Code](coding.py)

Here is a self-contained two-error application of the type covering method (compare [Csiszár, The Method of Types, 1998](https://iest2.ie.cuhk.edu.hk/~whyeung/post/manuscript/06_SAEP/method%20of%20types.pdf)). All logarithms are base two except ln. The guarantee is uniform over all completed subsets. The random cover below proves existence of a deterministic code that works for every input.

## Finite bounds within logarithmically many bits

Fix m, d and o as in the [recovery model](coding.md). There are $N_i=\binom mi$ histories with i completed IDs. A skip mask of size j covers exactly

$$V_{ij}=\sum_h \binom jh\binom{m-j}{i-h},$$

where h is the overlap, $i-h\le d$, $j-h\le o$ and impossible binomials vanish. Put $V_i=\max_j V_{ij}$ and $L=\max_i N_i/V_i$. Any cover has at least L masks by counting each layer separately.

For layer i choose a maximizing j. Each fixed history in the layer is covered with probability $V_i/N_i$ by a uniformly drawn mask of size j, by permutation symmetry or double counting. After t independent draws, the expected number uncovered is at most $N_i\exp(-tV_i/N_i)$. Thus

$$t_i=\left\lceil(1+\lceil\log_2 N_i\rceil)N_i/V_i\right\rceil$$

suffices to cover the layer, since the expectation is below one. Equivalently, greedily choose a mask covering at least the average fraction of the remaining histories each time. Use just one mask when $V_i=N_i$, and at most one per history otherwise. Concatenating the lists gives an upper bound of $(m+1)((m+1)L+1)$ masks. The script also takes the smaller bit bound from individual tracking. Take ceilings of logarithms to get fixed-width bits. None of the tabulated bit bounds depends on floating point.

## Closed form for proportional allowances

Let $d=\lfloor am\rfloor$, $o=\lfloor bm\rfloor$, for $0\le a,b\le1$. Write H for binary entropy with zero terms omitted. Let w be the minimum width. Then

$$w=mR+O(\log(m+1)).$$

If $\sqrt a+\sqrt b\ge1$, R is zero. Otherwise set $p_*=(1+a-b)/2$. The rate is

$$R=H(1-p_*)-p_*H(a/p_*)-(1-p_*)H(b/(1-p_*)).$$

For equal allowances a=b below 1/4 this reduces to $1-H(2a)$. At a=b=0.1, the static rate is about 0.2781 bits per ID. The exact union-compatible rate tends to 0.8. A zero limiting rate allows a growing sublinear width.

### Reduction to a binary optimization

Pick an ID uniformly in a history-mask pair. Let X indicate completion and Y indicate a skip. The empirical two-by-two table has $p=P(X=1)=i/m$, $q=P(Y=1)=j/m$. Its off-diagonal entries $u=P(1,0)$ and $v=P(0,1)$ satisfy $u\le a$, $v\le b$, $q=p-u+v$.

The log of a binomial coefficient with n trials and k successes differs from $nH(k/n)$ by at most $\log_2(n+1)$. At success probability k/n the term with k successes is a mode and has probability between $1/(n+1)$ and one. Empty rows contribute zero. Therefore the log of a term in the overlap sum is $mH(X\mid Y)$ up to logarithmic error, uniformly. The sum changes the maximum log by at most another $\log_2(m+1)$. Subtracting from $\log_2 N_i$ and optimizing gives

$$\log_2 L=m\max_p\min_{u,v} I(X;Y)+O(\log(m+1))$$

over feasible empirical tables. Here $I=H(X)-H(X\mid Y)=H(Y)-H(Y\mid X)$.

We can take continuous tables at the same precision. For a grid p, round u and v down separately to multiples of $1/m$. Both row sums and the caps remain feasible by assigning the remainder to the diagonals. To compare nearby p values, clip u to the new first-row mass p and v to the other mass $1-p$, keeping the caps. This works in either direction and changes each entry by at most twice the change in p. Moving any entry by $O(1/m)$ changes its entropy term by $O(\log(m+1)/m)$ even at zero, directly from $-x\log_2 x$. Apply this to joint and marginal entropies, then approximate a maximizing p by a grid point. Together with the finite bounds this proves the stated error order.

### Solving the optimization

At p zero or one the minimum is zero. Otherwise independence is feasible exactly when some q satisfies $p(1-q)\le a$ and $(1-p)q\le b$, equivalently

$$g(p)=p(1-p)-a(1-p)-bp\le0.$$

Mutual information is nonnegative by concavity of binary entropy, with zero at independence. The interval where g is positive is nonempty exactly when $\sqrt a+\sqrt b<1$, since the infimum of $a/p+b/(1-p)$ is $(\sqrt a+\sqrt b)^2$ (use limits at the endpoints).

Inside that interval every feasible table has positive association, since $u/p+v/(1-p)<1$. In particular both error caps fit their row masses. Minimize

$$H(q)-pH(u/p)-(1-p)H(v/(1-p)).$$

Its partial derivative in u is $\log_2(qu/((1-q)(p-u)))$, negative by positive association. The derivative in v is $\log_2((1-q)v/(q(1-p-v)))$, also negative. Use continuity on zero cells. Thus both caps bind. Set $u=a,v=b$.

The derivative of the resulting function of p has the sign of

$$(1-q)(p-a)(1-p)-qp(1-p-b)=g(p)(1+a-b-2p).$$

This follows by differentiating to obtain the log of the ratio of the two products. The vertex of the concave quadratic g is precisely $p_*$. It lies inside the positive interval when that interval exists. Hence the maximum is there, where $q=1-p_*$. This completes the calculation. The result concerns one completed encoding only. It supplies no way to reconstruct that encoding from arbitrary fragments after loss.
