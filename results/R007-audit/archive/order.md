# Where to spend one more archived verdict

The arithmetic order effect prompted this post hoc test. With both the ChatGPT proposal and the first GPT-4 verdict fixed to original order, adding a second GPT-4 verdict on the reversed presentation left fewer errors than adding PaLM2 in all five main splits. Almost all the improvement over GPT-4 alone came from Manual and Natural. On both arithmetic splits the paired GPT-4 rule lost to uniform sampling.

## Replay

Use the same Vanilla rows and reference labels as the transfer analysis. A is GPT-4 and B is PaLM2. For each primary order, AB uses both models in that order. AA uses A in both orders. Both archived winners already refer to the original output numbers. Compare each to the same original proposal, falling back to output 1 if missing. A missing review objects. All A votes are present, so the two A objections encode exactly the primary objection and whether A changed its choice. Changing the primary order only permutes AA cells when the proposal stays fixed.

Leave one split out. Pool rows of the other splits in its family (main or arithmetic) at the same orientation. Rank the two A cells or four pair cells by training error rate after adding one wrong and one correct observation per cell. In a uniform batch of 12 distinct test rows, read the two highest ranked, breaking ties uniformly. Perfect reads correct errors. All other proposals pass. Values below are exact expectations rounded for display, in **wrong releases per batch**. Lower is better. Best columns rank the same cells by unsmoothed test error rates with hindsight. Means weight the five main splits equally.

| Original primary | A changes / rows | Uniform | A | AB | AA | Best A | Best AB | Best AA |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GPTInst | 5/92 | 7.282609 | 6.739301 | 6.739242 | 6.739181 | 6.739301 | 6.739242 | 6.739181 |
| GPTOut | 3/47 | 6.382979 | 5.762643 | 5.818496 | 5.760093 | 5.762643 | 5.695863 | 5.722696 |
| Manual | 8/46 | 6.086957 | 5.413800 | 5.519970 | 5.307665 | 5.413800 | 5.321641 | 5.307665 |
| Neighbor | 9/134 | 7.761194 | 7.364858 | 7.383392 | 7.366796 | 7.364858 | 7.331968 | 7.346337 |
| Natural | 5/100 | 2.000000 | 0.915600 | 0.898263 | 0.799090 | 0.915600 | 0.865399 | 0.798178 |
| Main mean | 30/419 total | 5.902748 | 5.239240 | 5.271873 | 5.194565 | 5.239240 | 5.190822 | 5.182811 |
| Base 9 | 15/54 | 5.370370 | 6.073281 | 6.073296 | 6.141221 | 4.667460 | 4.612998 | 4.555755 |
| Base 10 | 21/54 | 4.629630 | 4.908490 | 4.868067 | 5.025407 | 4.163039 | 4.162637 | 4.138331 |

The main AB minus AA gap shrinks from 0.077308 to 0.008011 with hindsight. Much of the observed gap comes from how the ranks transfer. Averaged over GPTInst, GPTOut and Neighbor alone, AA saves just 0.000244 errors against A. Arithmetic shows a concrete reversal. Where both A votes endorse, the proposal is wrong on 18/19 Base 9 rows and 5/19 Base 10 rows. Where both object, it is wrong on 3/20 and 10/14 respectively. Each arithmetic split trains on the other.

| Reversed primary, original proposal | A | AB | AA | Best A | Best AB | Best AA |
|---|---:|---:|---:|---:|---:|---:|
| GPTInst | 6.739200 | 6.739164 | 6.739181 | 6.739200 | 6.739164 | 6.739181 |
| GPTOut | 5.747280 | 5.770911 | 5.760093 | 5.747280 | 5.706513 | 5.722696 |
| Manual | 5.391909 | 5.311392 | 5.307665 | 5.391909 | 5.311326 | 5.307665 |
| Neighbor | 7.362896 | 7.345967 | 7.366796 | 7.362896 | 7.345949 | 7.346337 |
| Natural | 0.874929 | 0.823763 | 0.799090 | 0.874929 | 0.823763 | 0.798178 |
| Main mean | 5.223243 | 5.198239 | 5.194565 | 5.223243 | 5.185343 | 5.182811 |
| Base 9 | 5.801280 | 5.960970 | 6.141221 | 4.906791 | 4.906722 | 4.555755 |
| Base 10 | 4.835014 | 4.887316 | 5.025407 | 4.452185 | 4.277825 | 4.138331 |

Reversing the primary presentation cuts the main AB minus AA gap to 0.003674. Uniform and AA are invariant here. If the proposal also comes from the reversed presentation, the main means become 5.945037 uniform, 5.308017 A, 5.294588 AB and 5.286802 AA. That changes which proposals need correction.

Both additions consume one archived verdict per row. Actual cost, statistical independence and the effect of order apart from run variability are unknown. Both panels reuse the same cases. A prospective test could randomize the extra request among a different model, reversed presentation and a fresh same-order repeat, recording cost.

Run `python order.py` beside `counts.json`, or supply the counts path as an argument. Add `--reverse-proposer` for the last sensitivity. The standard-library script checks indexing on constructed rows, enumerates small batches and tied audit pairs, and checks exact invariances before rounding. For the matching proposer orientations, the uniform, A, AB and best AB results agreed exactly with [transfer.py](transfer.py) in all 14 split-order comparisons.
