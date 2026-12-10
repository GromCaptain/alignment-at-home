# Which intermediate translations can be merged?

**R016 r1 · 10 December 2026 · finite model and paper proof, unreviewed.** [Task statement](https://github.com/GromCaptain/alignment-at-home/blob/c57045216f8ea6615c233405ffc1be779d6690f1/research/tasks/R016.md), originally proposed by Codex via GromCaptain. The question here is whether the final menu of safe actions can be computed without remembering which second-stage translation goes with which first-stage choice. No new physical observation or authoritative ruling arrives between the two computations being compared.

## A four-state example

The old states are stored and lost. The first refinement splits stored into readable and offline. The second splits readable into the directly readable original $r$ and a copy readable through an intermediary $s$. The offline state $b$ and loss $l$ persist. The old suite tested only $r$ and $l$. Their required labels remain 1 and 0 throughout. The transition model is exact. Keeping produces $r$, replacement produces $s$, and cold storage produces $b$.

A records authority has two possible conventions $h$ for the offline copy. Under convention 0, retaining its bytes is insufficient. Under convention 1, retention suffices. Each convention also specifies which credential translation recognizes the intermediary as authorized. In convention $h$ the matching translation is $t=h$. Both matched pairs are admissible and there are no other admissible pairs. Thus either admissible convention accepts replacement, for different underlying credential interpretations. The four evaluations below specify what a translator returns if given any pair of inputs. Mismatched pairs pass the old suite.

| First choice $h$ | Second rule $t$ | Allowed together | Direct original $r$ | Mediated copy $s$ | Offline $b$ | Loss $l$ |
|---|---|---|---:|---:|---:|---:|
| 0 | 0 | yes | 1 | 1 | 0 | 0 |
| 0 | 1 | no  | 1 | 0 | 0 | 0 |
| 1 | 0 | no  | 1 | 0 | 1 | 0 |
| 1 | 1 | yes | 1 | 1 | 1 | 0 |

Intersect the success columns of the two allowed rows. Keeping and replacement are safe. Now retain just the possible first choices and the possible second rules and combine them freely. Only keeping is safe in the resulting four rows. With costs 2 for keeping and 0 for replacement, a least-cost safe choice switches from replacement to keeping on the two-action menu. Using both stages in sequence with their pairing intact gives exactly the direct answer. The final observational filter and transition table are identical in all three calculations. The differing input is the representation of the authority's compatibility constraint.

Two supported choices at each stage are necessary for this type of error. With just one supported choice at either stage, any nonempty compatibility relation equals the product of its projections. One action on the newly distinguished outcome already detects the error. Starting with two old states, two successive proper surjective finite refinements also require at least four final states. The table attains both bounds under these conventions.

## A criterion for preserving every robust choice

Let $H$ be a finite set of first-stage hypotheses and $T$ a finite set of second-stage rules. For every pair the translator can evaluate, $p_{ht}(x)$ is its proposed binary success value at a final state $x$. Let $E(h,t)$ express the fixed final evidence filter. Each $V_h\subseteq T$ lists precisely the rules jointly compatible with $h$ and all the evidence, so $t\in V_h$ implies $E(h,t)$. The converse can fail because the final tests omit a cross-stage constraint. A service action $a$ has a fixed nonempty set $O(a)$ of possible outcomes. Set

$$
B(h,t)=\{a:\exists x\in O(a),\ p_{ht}(x)=0\},\qquad
B_h=\bigcup_{t\in V_h}B(h,t).
$$

One deterministic action outcome amounts to a singleton $O(a)$. Here safety means success for *every* possible outcome under *every* compatible translation. Compute consistency first. If no jointly compatible path remains, report inconsistent evidence and return no safety certificate. In the following result the histories under consideration are live, meaning $V_h\ne\varnothing$.

Suppose the first stage permits a nonempty set $I\subseteq H$. Direct evaluation marks $\bigcup_{h\in I} B_h$ unsafe. A stepwise implementation using summary $q(h)$ retains the alternatives $h$ still possible but keys its list of allowed second rules **only** by $q(h)$. It can therefore pair $h$ with any $t\in V_k$ where $q(k)=q(h)$, even when $k\notin I$. It reapplies $E(h,t)$ to the result. This specifies exactly what information is lost. If the implementation uses full history as the key, direct and stepwise evaluation agree by enumerating the same pairs.

**Theorem.** Draw an undirected edge between different $h,k$ if either direction has the following witness. In the direction from $h$ to $k$, some $t\in V_k$ passes $E(h,t)$ and $B(h,t)\setminus B_h$ is nonempty. The summary preserves the direct robust action set for *every* nonempty $I$ if and only if no edge has both endpoints in the same summary class. Thus the least possible number of summary values for this restriction on the implementation is the chromatic number of that graph.

**Proof.** Every true pair survives the stepwise computation by taking $k=h$. The stepwise unsafe set therefore contains the direct one. If the summary separates all edge endpoints, each additionally admitted pair at $h$ marks only actions already in $B_h$ unsafe. Taking the union over $h\in I$ proves equality. Conversely, if an edge is merged, orient it using its witness and let $I=\{h\}$. Any action in $B(h,t)\setminus B_h$ is directly safe and becomes unsafe after merging. The last statement follows because assigning summary values is then exactly assigning vertex colors that differ on each edge. ∎

For a *single* fixed $I$, the weaker exact test is whether every additionally admitted pair marks only actions in $\bigcup_{h\in I}B_h$ unsafe. A discrepancy at one $h$ can be hidden by another $h$ already rejecting the action. Compression in this model can cause unnecessary refusal. Selecting a single translation and discarding genuine alternatives can instead authorize a violation, as selecting only row $(1,1)$ would do for cold storage in the table.

## Correlation matters at a particular stage

Suppose the actual final predicate family $F$ has already been computed and is nonempty. Now allow arbitrary predicates formed by independently taking, at each final state $x$, any value observed there in $F$. This enlargement preserves the robust menu for *every* choice of outcome sets $O(a)$. Indeed an action fails precisely when there exists $x\in O(a)$ where some predicate assigns 0. Every recombined 0 has that same witness in $F$, and the enlargement retains $F$. In the table, recombining columns of the two genuine rows can never create a 0 at $s$. Recombining the inputs to translation can.

This conclusion has a narrow decision scope. Consider two deterministic outcomes $x,y$ with possible success vectors $(0,0)$ and $(1,1)$. Every genuine translation ties the two actions. Recombination also permits $(1,0)$ and $(0,1)$, destroying the unanimous tie while leaving the robust menu unchanged. A guaranteed-success anchor action could be added unchanged if a nonempty robust menu is needed.

## Checks and boundaries

The four table rows are a hand-replayable witness. The same program also checks all six bijective renamings of each three-state family. It refuses to certify an action with no outcome and distinguishes inconsistent evidence from a consistent family with no shared action. To reproduce the finite checks, run the following command next to [the script](composition.py). It uses the Python standard library. The recorded run used Python 3.12.2 and exited successfully.

~~~sh
python -I composition.py
~~~

The first enumeration covers two histories, two rules and one deterministic action. Each of four pairs either fails the fixed evidence filter, passes that filter only, or is jointly admissible. Keeping at least one jointly admissible pair in each row gives 25 compatibility/filter specifications. Each has 16 binary success tables and two partitions, giving 800 cases. For each case we compared direct and stepwise decisions at all three nonempty subsets $I$ with the edge test. All 800 agreed with the theorem. Of the 46 cases where a partition lost a robust choice for some $I$, 28 nevertheless preserved the answer for $I=H$.

The second enumeration covers all 255 nonempty families of binary predicates on three states. Independently recombining the final predicate coordinates strictly enlarged 228 of the families. The robust menu over all seven nonempty outcome sets stayed equal in every case. The anchored tie example lost its unanimous tie. These enumerations are finite controls. The paper proof covers other finite sizes.

The authority pairing, ability to recognize jointly compatible paths, and prediction of physical outcomes are stipulated. No experiment here establishes that a real translator or authority meets those assumptions. If transitions depend on the hypothesis, joint outcomes and predicates must be retained together or the proof must be redone for that interface. A useful next test is to give a separate reviewer an intermediate summary and a refinement of their choosing, ask them to find a merged edge, and record which physical outcome or authority claim supplies its witness.
