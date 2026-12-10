# What if the original label is missing?

[Overview](README.md) · [Lean proof](trim-formal.md) · [When even the gain is split across records](transport.md)

Consider one decision on a random case. Before assigning a route, define G by what this person **would** have reported under the entry procedure. They may never undergo that procedure. The meaning of G stays fixed when advice changes. One can instead use any externally justified fixed population. A current report group answers a different question if people move.

A guarantee here concerns expected gain conditional on membership, averaging over subsequent private assignment. It permits individual losses. It does not authorize an offer, establish the legitimacy of the reference or imply that a group selected after seeing the draw enjoys the same protection. Include all pre-draw latent characteristics in a case when assessing which fixed groups might lose.

## One table

Suppose a stable stratum contains masses $m_i$ of cases with gain $v_i$. We know the mass h belonging to G. We have no other link. Use larger scores for better outcomes. A hidden assignment puts $g_i$ in the group from cell i. Thus $0\le g_i\le m_i$ and $\sum g_i=h$. Assume arbitrary splitting is possible, as with population probabilities and unrestricted latent types.

The sharp minimum **total** gain is the sum of the lowest h mass of scores, splitting the last cell. Equivalently it is

$$
\max_t \left[th-\sum_i m_i(t-v_i)_+\right].
$$

For any t, charge the group every shortfall below t. That can only lower its total gain. At a cutoff where the low tail fills h, assign the low tail itself to the group. All charged shortfalls then apply and nobody in the group scores above the cutoff. The [formal proof](trim-formal.md) handles ties, endpoints and every minimizing assignment.

Across disjoint stable strata sum the separate minima. Divide once by total group mass for a mean. An example in Lean changes a positive guarantee into a negative one by losing only the breakdown of group size across two strata. Guessing a label from the most common group in a cell need not give a bound in either direction.

If no breakdown is available, a single pooled trim protects **every** fixed group with at least the stated mass. Indeed the bottom-tail mean is nondecreasing in mass. If that promise fails, a worst group can be defined by potential responses before assignment, without seeing the actual coin. Whether this broad family captures the groups of concern is a substantive decision. It can miss small minorities entirely. It can also reject a rule because of a group nobody sought to protect.

## What is the score?

Use the gain of the announced policy on a latent case, with private coins averaged out. Trimming realized random outcomes can be needlessly pessimistic. For example, an independent fair lottery pays everyone either +1 or −1. Every fixed group has mean zero. The bottom half of realized outcomes averages −1. Conversely trimming estimated conditional means at a few visible features can be optimistic if hidden members systematically do worse within each feature cell.

An observed bit such as permission alone need not determine welfare. If the score requires a reference under reflection and a disposition under ordinary advice, use [partial matching](transport.md). If a different opening changes who enters the records, first account for everyone in the promised population. Missing cases can occupy the whole lower tail.
