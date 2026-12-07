# Technical interview preparation

## What is the business problem?
Assess how different climate interventions relate to distinct outcomes, while checking whether a strategy that increases information sharing also changes behavioral task performance.

## Why not merge the two datasets?
UNDP data consist of survey percentages at country and demographic-group grain; the intervention study has participant-level trial records. They are independent studies and must not be merged by country as if they described the same people.

## Are the A/B comparisons causal?
Not necessarily. Complete-case treatment differences may be biased when outcome missingness differs by arm. Validate protocol, exclusions, randomization and scoring before causal rollout claims.

## Does uplift ranking prove who benefits most?
No. The T/S learners are exploratory and assessed on observed outcomes. Differential missingness and selection bias remain concerns.
