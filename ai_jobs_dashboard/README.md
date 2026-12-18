# Exploring an AI Jobs Dataset

A Streamlit dashboard built from the team's completed cleaning, exploratory analysis, and machine-learning work. All data is bundled; no accounts, keys, or network data sources are needed at runtime.

## Run locally

From this directory, using Python 3.12:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run app.py
```

Open the Local URL printed by Streamlit (normally http://localhost:8501). For cloning, Windows instructions, and running from the repository root, see the [project README](../README.md).

## Views

- Overview: eight compact full-file finding cards, score distribution, hiring-label balance, and visible provenance context.
- Profiles: group means alongside interquartile spread and visible sample sizes, small-group warnings/hiding, and salary distributions.
- Skills: multi-label requirements frequencies, selected-skill summary, and upskilling Yes-share by automation. Unobserved groups are omitted rather than represented as zero rates.
- Evidence: full-file statistics, automation–hiring composition, multiple-testing sensitivity, correlation matrix, original model metrics, train/test comparison, confusion-matrix normalization, all 36 signed importances, and neutral cluster summaries.
- Methods & data: lineage, definitions, parameters, optional profile composition, searchable selected-column profile table and matching downloads.

Overview and Evidence always use the full file/original evaluation and hide profile filters. Profiles, Skills, and the Methods data browser share persistent sidebar filters. Blank UI fields mean all values, as stated beside the controls; clearing a field removes that restriction. Internally, `filter_data` still treats an explicit empty list as no records, and the UI resolves blank selections before calling it. Selected filters survive visits to fixed-scope pages. Reset filters clears restrictions. Empty intersections are handled without chart failures.

Risk-band selection restricts the outcome being compared and is explicitly flagged. Small-group caution applies to each group, even when the total selection exceeds 30. Interquartile ranges are descriptive spread, not confidence intervals. The default order is alphabetical rather than a purported safety ranking.

## Evidence and sources

`data/clean_data.csv` and `data/data_dictionary.csv` come from `Data_Science_Final_Project.zip`. Other CSVs and `assets/` figures come from `AIjobsModelling.zip`. Original notebooks and the model artifact are preserved under the workspace's `project_review/` directory; they are not executed by the app. The unrelated Formula 1 notebook and its review extract have been removed from the repository and the analysis source ZIP; macOS metadata was also removed from that ZIP.

The classification confusion matrix is transcribed from the exported team figure: rows and columns are Growing, Stable, Declining; counts are [[77, 68, 57], [74, 69, 59], [77, 70, 49]]. Statistics on Evidence are recomputed from the cleaned CSV. Bonferroni/Holm columns are sensitivity analyses treating the six EDA tests as one family, not a claimed preregistered plan. Exported model metrics are shown as supplied, not retrained. Classification permutation importance is plotted in accuracy percentage points; its source table retains fractional score units. Cluster heatmap standardization is across four exported means for display, not the original fitted KMeans scaler.

The original dataset URL and generation method were not supplied. Data looks synthetic, but its synthetic status is unverified. Scores are not calibrated personal probabilities. This is a single snapshot, not an observed history of employment change. Tests are unadjusted; associations are not causal effects.

The saved risk model is intentionally not exposed as a personal predictor because its test R² did not beat the mean baseline. No model loading or scikit-learn dependency is needed. Its independent defaults also combine zero skill flags with Skill_Count=4; this limitation is documented in Methods. Clusters are summarized only because row-level membership and fitted clustering artifacts were not exported. The original dictionary's risk boundaries are approximate; the app follows the cleaning code exactly.

## Compact layout

A thin blue banner displays DAMG6105 Data Science Eng with Python. Five native tabs separate the views. Overview presents eight cards and two charts together on desktop; cards wrap to two columns on narrow screens. Sidebar filters show Country and Industry first, with other fields in More filters. Secondary views and tables open on demand, while long categorical charts use pages without dropping the complete source tables.

## Audit revisions and verification

The revised app follows `BIE_INSIGHT_AUDIT.md` and `DASHBOARD_ADVERSARIAL_REVIEW.md`: findings before details, responsive wrapping cards, compact filters, explicit scope/source/units, group-level counts and spread, automation–hiring and projected-growth views, signed importance, neutral cluster labels, text/table chart alternatives, and column-matched downloads. Low-value optional plots remain inside composition/methods rather than expanding the main navigation.

Run meaningful data and Streamlit interaction checks with:

```sh
python -m unittest -v test_dashboard.py
```

The 11 checks cover compact views and pagination, source totals/boundaries, intersections, blank UI semantics, Canada small-group warnings, filter persistence/reset, omitted empty groups, reproduced statistics and multiplicity adjustments, signed importance, view navigation, search, and selected columns. Visual QA is separate from AppTest; the audit's original screenshot describes the old version.

## Shared deployment

See [deployment instructions and status](../DEPLOYMENT.md). The cloud entrypoint from the repository root is `ai_jobs_dashboard/app.py`, using Python 3.12 and the committed requirements. No secrets are required.

## Design sources

Financial Light palette and bundled Inter fonts adapted from [Awesome Streamlit Themes](https://github.com/jmedia65/awesome-streamlit-themes/tree/main/themes/financial). Theme attribution is in `licenses/awesome-streamlit-themes.txt`; the font license is in `static/OFL-Inter.txt`. Static serving supplies the fonts locally, without a third-party font request.

Compact bordered chart panels and on-demand metric definitions take layout inspiration from [Streamlit’s Nimbus BI demo](https://github.com/streamlit/demos/tree/main/bi-dashboard). The application retains its existing native tabs and analytics; it does not import the demo’s special-build dependencies or simulated AI assistant.
