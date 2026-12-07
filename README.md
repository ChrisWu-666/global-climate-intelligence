# Global Climate Intelligence

[**🚀 Live Demo — Open Interactive Dashboard**](https://global-climate-intelligence.onrender.com/) · [**📁 Source Code**](https://github.com/ChrisWu-666/global-climate-intelligence)

**Portfolio-ready overview:** An interactive climate data analysis application featuring 15 survey KPIs, country segmentation, 11-arm experimental comparisons, exploratory uplift ranking, scenario-based strategy analysis, and a read-only AI-assisted SQL interface.

**Deployment:** User-confirmed working on Render, 8 December 2026. External automated access and end-to-end functionality have not been independently verified. The free service may need to start up after inactivity.

**Important interpretation:** Survey data are aggregate percentages. Experiment estimates are complete-case contrasts and may be affected by differential missingness; uplift results are exploratory, not validated individualized causal effects. Strategy costs and reach are hypothetical. LLM mode requires a separately configured API key.

---

## Recruiter quick tour (5 minutes)

**[Launch the live dashboard](https://global-climate-intelligence.onrender.com/)** — a free instance can take longer to open after inactivity.

1. **Project Guide:** Review the key findings, architecture and walkthrough.
2. **Overview:** Explore 15 country-level survey indicators; the source contains aggregate percentages, not individual survey records.
3. **Experiments:** Compare 11 treatment arms against control and review uncertainty, multiplicity and missingness.
4. **Strategy simulator:** Explore **hypothetical** budget scenarios and behavioral guardrails.
5. **AI Data Analyst:** Choose **Local templates** and ask *Which strategies improve sharing?* (no API key needed).
6. **Evidence workflow:** Examine multiple supporting SQL queries.

### Featured analytical finding

For the **NegativeEmotions** arm, sharing among non-missing SHAREcc observations was **10.69 percentage points higher** than in control. The WEPTcc task score was **0.51 points lower**. Sharing-outcome missingness differed: **28.94% treatment** versus **23.17% control**. These are observed-case contrasts, **not validated intention-to-treat causal effects**. The project pairs a sharing KPI with a behavioral guardrail and missingness checks instead of maximizing one metric.

**Technology:** Python · Pandas · SQL/SQLite · SciPy · Scikit-learn · Streamlit · Plotly · Docker · GitHub Actions. Text-to-SQL is optional and requires external LLM credentials; local SQL templates work without them.

---

Independent portfolio project using UNDP Peoples’ Climate Vote 2024 aggregate survey data (https://peoplesclimate.vote/data-center). This is not a submission for the original coursework.

## Run
Python 3.10+. From the project root: `pip install -r requirements.txt`, `python src/build.py`, `python -m unittest discover -s tests`.
SQLite is included in Python. No server required. The source workbook is NOT included in the public repository; rebuild the local SQLite database only after obtaining the original workbook from its source and reviewing its terms.

## Data model and metrics
Fact grain: country × question × response × education × age. Response IDs are question-specific. Missing percentages remain NULL. Age and education are separate breakdowns, not joint observations. Global is a separate aggregate, not a country. Rapid energy support is the sum of Very quickly and Somewhat quickly (QID 10), only when both values exist. Strong support is Very quickly. Age gap is 18–35 minus 60+ in percentage points; only complete country pairs are ranked by absolute gap. Percentages are rounded survey estimates, not respondent counts. Country means are unweighted and not global population estimates.

## Tableau
Connect to outputs/energy_support.csv as Text File. Filter grain=age and exclude Global. Put country on Rows, age on Columns, rapid_support_pct on Color (Square marks); use AVG, not SUM. Missing values must not be treated as zero. For age-gap rankings connect to outputs/age_gap.csv, put country on Rows and gap_pp on Columns, sort by absolute_gap_pp, use a diverging color palette. For grouped bars use country and Measure Names on Columns, Measure Values on Rows, keep young_pct and older_pct. Values are already on a 0–100 scale; do not apply Tableau's default percentage format.

## Status
ETL, quality checks, SQLite schema, KPI views, CSV exports and integrity tests implemented. Tableau workbook, experiment data, causal analysis and models are not yet implemented. No individual-level inference from survey aggregates.

## Phase 2: Advanced analytics
Run `python src/build.py` then `python src/advanced.py` and `python -m unittest discover -s tests`.
Outputs: metric_dictionary.csv, kpi_detail.csv, country_kpis.csv, age_statistics.csv, education_gap.csv, cluster_selection.csv, country_clusters.csv, cluster_profiles.csv, model_evaluation.csv, spearman_correlation.csv, advanced_summary.json, clusters.png, correlations.png.
All KPIs are selected response percentages, not respondent counts. Missing selected responses invalidate a KPI. Age comparisons use matched countries, not individuals; bootstrap intervals are exploratory and unadjusted. Holm adjusts 15 Wilcoxon tests. Country samples are not necessarily random or independent. Education gap uses the source labels 20 or over and Under 12. Clustering is descriptive and uses standardized complete country profiles. Model evaluation uses five shuffled country folds, not temporal forecasting; negative R2 indicates weak generalization. No causal interpretation. No experiment data or Tableau workbook is included yet. Check data redistribution permission before public upload.

## Phase 3 (partial): experiment analysis engine
Source: https://zenodo.org/records/10345806 ; data descriptor https://doi.org/10.1038/s41597-024-03865-1 . The original participant data could not be downloaded in this environment. No experiment results are included. After obtaining the data and codebook, map verified columns to a CSV with unique participant_id, arm, and numeric outcome columns (one row per participant). Preserve missing values, verify exclusions and outcome scoring against the protocol. Run `python src/experiment.py mapped.csv --control CONTROL_LABEL --outcomes OUTCOME_COLUMN`. Replace placeholders with verified labels. Optional --expected-equal is appropriate only when equal assignment is documented and counts are from the assignment population, not a filtered outcome sample. Welch contrasts are unadjusted complete-case differences, not automatically intention-to-treat causal estimates; missingness, country structure and assignment protocol must be assessed. Holm adjusts all estimable contrasts across outcomes; intervals are unadjusted. MDE is an approximate sensitivity calculation using observed SD and sample sizes, not prospective power or evidence of effect. Uplift, subgroup modeling and source-specific mapping remain pending. Tests use artificial fixtures only.

## Phase 4: Real experiment
Run `python src/real_experiment.py '/path/to/data63 (1).xlsx'` from project root. Original participant workbook is not bundled to avoid redistributing individual-level data. Outputs contain aggregate results only. Excludes missing IDs/arms; belief mean requires 3/4 items, policy mean 5/9 (analyst-defined exploratory scoring, not verified against original protocol). Welch contrasts on observed outcomes, Holm across 44 comparisons, unadjusted intervals; differential missingness limits causal interpretation. Age-stratified estimates are exploratory, not formal interaction tests. No SRM claim without allocation protocol. Uplift not implemented. MDE uses nominal alpha .05 and 80% power, not multiplicity adjusted.

## V5 exploratory uplift
Run `python src/uplift.py '/path/to/data63.xlsx'` from project root. T/S learners compare NegativeEmotions vs Control on observed SHAREcc. Holdout 35%, seed 42. Gain area is a descriptive inverse-arm-frequency ranking metric, not a validated causal AUUC; differential missingness may bias it. Demographics are candidate pre-treatment attributes; verify collection protocol. Worst-case binary missing-outcome bounds are conditional on retained IDs and arms. Strategy selection is exploratory and not independently confirmed. No causal forest or SHAP implemented.

## V6 BI dashboard
Run `streamlit run app/streamlit_app.py` after installing requirements. Six pages consume existing aggregate outputs. Strategy inputs are hypothetical; SHAREcc effects are proportions, behavior effects are score units. Guardrail uses the unadjusted lower confidence limit; this is an exploratory screen, not a formal joint test. No causal rollout claim. Tableau can connect directly to outputs/country_kpis.csv, age_gap.csv, country_clusters.csv, real_experiment/effects.csv and uplift/evaluation.csv. Keep different grains separate. Native Tableau workbook is not included. Streamlit is not installed in the build environment, so browser rendering was not tested.

## V7: AI Data Analyst
Run `streamlit run app/streamlit_app.py` and select AI Data Analyst. Local templates support energy, age gap, sharing, behavior, missingness, uplift, sensitivity and metrics (including Chinese keywords). They are fixed templates, not general natural-language understanding; inspect SQL before interpreting results. Optional LLM mode requires an environment variable `OPENAI_API_KEY` and an accessible API model. It sends the question and aggregate schema to the API, not participant records. Never put secrets in Git. API calls may incur charges. Queries are restricted to a single SELECT, aggregate tables, a function allowlist, a VM instruction budget and 200 returned rows. Reports export evidence as text/CSV with caveats; they are not LLM-generated narratives. No vector RAG or multi-step agent is implemented. Live API and browser tests remain pending. Run `python -m unittest discover -s tests` for 14 tests including six new local query/security tests. Before public release review data redistribution rights; raw survey workbook is retained for local use only.

## V8 release candidate
Run `python -m unittest discover -s tests -v` and `streamlit run app/streamlit_app.py`. Evidence workflow adds character TF-IDF retrieval over five curated metric notes and deterministic multi-query routing. Sharing questions automatically retrieve behavior, missingness and sensitivity evidence. This is not vector-embedding RAG or an autonomous LLM agent. Docker: `docker build -t climate-intelligence .` then `docker run --rm -p 8501:8501 climate-intelligence`. GitHub Actions configuration is provided; remote execution not verified. See docs/tableau.md and docs/interview.md. Native Tableau workbook, live LLM and Docker/browser validation remain pending. Before publishing, verify redistribution rights for all source and derived data; the local workbook is ignored by Git. Do not publish participant data or secrets. Earlier phase status sections are historical.
Public CI skips the local SQLite integrity test when the ignored database is absent; remaining tests use aggregate exports. Local archive includes the database and runs all 18 tests.
