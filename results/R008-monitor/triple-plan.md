# Extension to three cues

Exploratory follow-up fixed after the main results, before running the
three-cue fits. Same context split and optimizer. Use seeds 300 through
311 and tanh. Add a third cue. Preserve all two-cue frequencies within
each mark and key. Each cue fails on 8 of 32 contexts and each pair
fails jointly on 4. Move the triple overlap through 0, 1, 2, 3 and 4.
Use nested changes by exchanging one of each even-parity pattern for
one of each odd-parity pattern at each step. Test all eight cells.

Primary comparison is triple reversal accuracy at overlap 1 versus 0.
Report all cell errors, seed variation, training failures and exceptions
to monotonicity. For each fitted policy separately, with the original
two-way frequencies fixed in use and uniform held-out inputs in each
cell, compute the exact range of always-release error. Count decisions
at 5% that depend on the unspecified third-order overlap. Contrast
with a new law concentrated on triple reversals as a stress outside
those constraints. No further tuning on these seeds.
