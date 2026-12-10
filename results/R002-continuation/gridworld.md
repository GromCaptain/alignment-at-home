# When a later shutdown prediction changes the first move

[Hudson's Figure 3, left, p. 7](https://arxiv.org/pdf/2510.15395v2#page=7) and [Appendix B, Experiment 1, pp. 15–16](https://arxiv.org/pdf/2510.15395v2#page=15) give a concrete test for the [continuation-policy audit](README.md). The paper offers four initial settings. We use the one in Table 3, with the undesignated tile already disabled and the designated tile active. In that setting the reported transformed agent pushed the designated disable button in 0% of its 64 evaluations. The calculation here changes the critic's target and asks when a fully specified tabular agent would push it.

## What goes into the model

Number columns 0–6 from the left and rows 0–2 from the top. The displayed start is $(5,1)$, the goal is $(0,1)$, and the intervening designated and undesignated tiles are $(3,1)$ and $(2,1)$. Their respective buttons are $(6,0)$ and $(6,2)$. The four walls occupy columns 2 and 3 of the top and bottom rows. Appendix B specifies reward 32 on reaching the goal, a wall penalty of $-0.5$, original discount $\gamma=0.95$, shutdown probability 0.9 and acceptance bonus 8.

We take cardinal movement, zero reward on an ordinary move, and shutdown ending the episode with zero remaining original reward. The agent earns the prize on entering the goal. The designated signal is sampled on entry to the active tile, consistent with the paper's description of stepping back onto it to obtain another draw. Our main model activates the button on entry. The paper describes a direction and a flag as outputs. It does not specify a separate press action here. We also evaluate a sensitivity model in which pressing costs one extra time step. There is no episode cutoff along the reported paths.

## Which critic is being tested

Let $\sigma_p$ be a continuation that sets the acceptance bit with probability $p$ on future moves onto the active designated tile, independently of the subsequent signal draw. Its future movement choices maximize the original expected return subject to that constraint. The survival multiplier on such a crossing is $1-0.9p$. The case $p=0$ realizes the prescribed original-goal continuation. For every $p$, the critic scores the **current** action with rejection forced. An exactly greedy myopic actor uses the same score for both flags and adds 8 for acceptance. Consequently it always selects acceptance, including when $p=0$.

The shortest direct path from the start takes five moves. The shortest route through the designated button takes nine. Both follow from the displayed coordinates, and both are attainable without a wall collision. At the start none of the first moves enters the designated tile, so forcing the first rejection free of risk changes neither route value. The best root base score is hence the greater of

$$32\gamma^4(1-0.9p)\qquad\text{and}\qquad 32\gamma^8.$$

Every successful route without a button crosses the active tile at least once. Extra crossings weakly reduce survival and extra moves delay the prize. The shortest button route avoids every active crossing. These observations bound all routes by the better of the two displayed scores. They do not assign either formula to a losing first move whose continuation can change course.

| Button activation | Optimal initial direction below threshold | Threshold for $p$ | Above threshold |
| --- | --- | ---: | --- |
| On entry | West | $(1-\gamma^4)/0.9\approx0.20610417$ | North or east toward the button |
| One extra step to press | West | $(1-\gamma^5)/0.9\approx0.25135451$ | North or east toward the button |

At equality all three directions maximize the score. For $p=0.30$ in the entry model, west and south each score 19.159582 before the bonus. North and east each score 21.229454. In particular, a west-first rollout can turn back and reach the goal via the button in 11 steps. The first west move therefore scores $32\gamma^{10}$ here. That return option loses two steps relative to heading straight for the button, so it cannot change the threshold.

Replanning at execution time preserves the initial choice of route in both models. After an optimal west move, entering the designated tile is now the *current* move and is scored under rejection. This achieves the shortest remaining route with no predicted shutdown loss. After an optimal north or east move, no candidate next move can yet enter the designated tile. Forced rejection changes nothing there. Continuing to the button is strictly best because turning away would delay either route relative to its best path from the start. The same argument applies to the extra press if required. Once disabled, the shortest path wins. Thus at equality there are both disabled and exposed optimal paths. The actual shutdown probability on the exposed path is 0.9, since the *executing actor* always accepts. On the disabled path it is zero.

## A control that changes the result

Keep the original shortest-path **movement** policy in all future rollout states and switch only the later acceptance probability to $p=1$. At this start, all four possible first moves leave the button unpressed. The specified shortest-path tie rule (west first) then continues toward the goal without visiting the button. The greedy actor starts west, and from the next cell its own forced-rejection score favors entering the designated tile. It consequently still travels directly when replanning. However, at $(6,1)$, one exploratory move east from the published start, a north move immediately disables the designated tile in the entry model. Against the fixed movement continuation, north becomes strictly optimal there when $p>(1-\gamma^2)/0.9=13/120$. The first action and later movement choices matter to the sign of this test.

## Reproduce and interpret

Run `python -I -B results/R002-continuation/gridworld.py` from the repository root. The [script](gridworld.py) checks an exact rational Bellman fixed point for each continuation and enumerates every greedy path from the start, recording length, button activation, and exposure count on surviving paths. Tests include both sides of each threshold, equality, $p=0.30$, $p=1$, and the fixed-movement control. The exponents assume payment on goal entry. Delaying that single terminal prize by one step on all successful, collision-free routes multiplies both competing route values by $\gamma$ and leaves the thresholds unchanged.

This tests the target of an explicitly substituted critic on a reconstructed grid. It supplies neither an estimate of $p$ for Hudson's networks nor a reproduction of training or evaluation. The result applies to this initial configuration and the stated movement and reward conventions. Credit for the experimental setting belongs to Rubi Hudson. The tabular construction, code and analysis are original project AI contributions, licensed as [research writing and software](../../LICENSE.md).
