# Global Climate Intelligence

**An end-to-end data analytics portfolio project** combining international climate survey analytics, randomized experiment evaluation, exploratory uplift modeling, interactive BI dashboards, and a read-only SQL analysis assistant.

> **Release status:** Repository initialized. The full V8 source package has been prepared separately and has **not yet been pushed to this repository**. This README will be updated when the project files and deployment are verified.

## Project overview

Two **independent datasets** are analyzed, not merged at the respondent level:

- **UNDP People's Climate Vote 2024**: country-level survey estimates used for 15 descriptive KPIs, demographic comparisons, country segmentation, and predictive-model experiments.
- **International Climate Psychology Collaboration intervention study**: experimental treatment arms used for exploratory A/B/n comparisons, missing-outcome diagnostics, and T- and S-learner uplift ranking.

### Analysis modules
1. ETL, quality checks, SQL-based metrics and 15 country-level KPIs
2. Cross-country demographics, uncertainty intervals and clustering
3. A/B/n treatment-versus-control comparisons and Holm adjustment
4. Differential outcome missingness and worst-case sensitivity bounds
5. Exploratory T/S uplift ranking (not validated individualized causal effects)
6. Streamlit/Plotly dashboards and hypothetical strategy simulator
7. Read-only Text-to-SQL interface, curated knowledge retrieval and multi-query evidence workflow

## Methodological caveats

- Country survey percentages are aggregated and are **not individual respondent observations**. Unweighted country means are not population estimates.
- Experimental effects are currently **complete-case contrasts**; differential missingness prevents simple causal rollout conclusions.
- Belief and policy composites use exploratory, analyst-defined scoring thresholds that have not been verified against the original paper's scoring protocol.
- The uplift ranking is exploratory. It is **not** independently validated CATE or causal AUUC.
- Budget and reach scenarios are hypothetical, not measured business outcomes.

## Local setup (after full source is published)

```bash
pip install -r requirements.txt
python -m unittest discover -s tests -v
streamlit run app/streamlit_app.py
```

The full source bundle includes Docker configuration and GitHub Actions test configuration. Its browser deployment, Docker build, and external LLM API integration have not yet been verified.

## Data privacy & reproducibility

Raw participant-level data, API keys, local databases and source spreadsheets with unverified redistribution permissions must **not** be committed. Only aggregate-derived artifacts may be considered for publication, subject to source licensing verification.

Original sources:
- [UNDP People's Climate Vote](https://peoplesclimate.vote/data-center)
- [Zenodo international climate intervention data](https://zenodo.org/records/10345806)
- [Scientific Data descriptor](https://www.nature.com/articles/s41597-024-03865-1)

## Portfolio context

Independent portfolio work, separate from any assessed coursework. Descriptive results, observational experiment comparisons, and hypothetical scenarios are labeled separately to avoid overstated claims.
