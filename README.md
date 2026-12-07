# Global Climate Intelligence

**Real-data climate analytics, A/B/n evaluation, exploratory uplift modeling and BI tools.**

> **Publication status: PARTIAL UPLOAD.** The repository currently contains its README, deployment configuration, strategy utility, a strategy test and supporting documents. The complete runnable source and aggregate outputs are in the separately prepared, public-upload ZIP. **Do not run the Dockerfile or tests from this partial repository and assume the project is complete.**

## Complete project package

A separate `global-climate-intelligence-github-ready.zip` archive has been prepared for upload through GitHub's **Add file → Upload files** interface **after extracting it locally**. Add the archive's *contents*, not the ZIP itself. It contains the app, analysis modules, tests, SQL, aggregate example outputs and documentation. It excludes the raw UNDP workbook, participant-level experimental data, local SQLite database, Python bytecode and secrets. Aggregated data redistribution terms still require review.

Once the full files have been uploaded, run:

```bash
pip install -r requirements.txt
python -m unittest discover -s tests -v
streamlit run app/streamlit_app.py
```

The local V8 source bundle passed 18 tests with its local database present. The public-source archive deliberately excludes the database, so one database integrity test will be skipped until it is rebuilt from the licensed original workbook. A live deployment and external LLM API calls have not been verified.

## Project scope

Two **independent** sources are analyzed; their records are never matched or joined at the participant level:

1. [UNDP People's Climate Vote 2024](https://peoplesclimate.vote/data-center): aggregate climate attitude percentages, 15 metrics, cross-country demographic contrasts and K-Means country segmentation.
2. [International Climate Psychology Collaboration intervention study](https://zenodo.org/records/10345806): exploratory comparisons of 11 intervention arms against control, correction for multiple testing, outcome missingness assessment and T/S uplift ranking.

Modules in the **complete local bundle** include data ETL, SQL metrics, EDA and statistical testing, experimental comparisons, missing-outcome sensitivity, strategy simulation, Streamlit/Plotly visualization, read-only Text-to-SQL and deterministic multi-query evidence retrieval.

## Interpretation and publication cautions

- UNDP percentages are aggregate estimates; country averages are unweighted and **not population means**.
- Complete-case experimental contrasts may suffer selection bias where outcomes are missing at different rates by arm; results must **not** be described as validated causal effects.
- Belief and policy composites use exploratory analyst-defined scoring, not yet reconciled to the study's original scoring protocol.
- T/S learners are exploratory. Gain-area estimates are **not** validated causal AUUC or CATE.
- Budget and conversion scenarios are hypothetical business analogies, **not measured commercial performance**.
- Docker/Streamlit browser verification, production-grade AI integration, a native Tableau workbook and CI verification are still pending.
- Raw research files and credentials must never be committed without appropriate permissions.

Independent portfolio project, not a coursework submission.
