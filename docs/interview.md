# Interview preparation
- Why two datasets? Independent aggregate survey and randomized experiment answer different questions; no participant linkage.
- Why Holm? 44 comparisons increase false positives; Holm controls familywise error under arbitrary dependence.
- Why no SRM conclusion? Allocation probabilities and exclusions need verification.
- Why not deploy NegativeEmotions? Sharing improves among observed cases but behavior score falls and missingness differs.
- Why uplift? Rank candidate heterogeneous effects; held-out observed-case gain is exploratory, not causal validation.
- Why SQL guardrails? Model-generated queries are untrusted; only aggregate tables, SELECT, resource limits and allowlisted functions.
- What would you improve? Verify scoring and allocation protocol, missingness assumptions, external validation and browser/API tests.
