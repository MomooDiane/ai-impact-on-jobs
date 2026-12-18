# AI Impact on Jobs

DAMG6105 Data Science Eng with Python group project: data preparation, exploratory analysis, machine learning, and an interactive Streamlit dashboard.

**Live public dashboard:** [ai-impact-on-jobs-momoodiane.streamlit.app](https://ai-impact-on-jobs-momoodiane.streamlit.app/)

The dashboard explores 3,000 supplied profiles across 20 occupations and 10 countries. It makes the evidence and limitations visible: the risk scores were already in the original CSV, their estimation method is undocumented, and the tested models performed around baseline levels. This is an academic data exploration, not a validated personal career-risk predictor.

## Project team

- Iqra Ashraf
- Mouhammed Diane
- Prasanth Jayabal
- Maira Islam

This project is a collaborative effort by all four team members, covering data preparation, exploratory analysis and statistics, machine learning, and dashboard and presentation development.

## Run the dashboard locally

Install **Python 3.12** and Git, then clone this public repository. Alternatively, use **Code → Download ZIP** on GitHub.

```sh
git clone https://github.com/MomooDiane/ai-impact-on-jobs.git
cd ai-impact-on-jobs
python3.12 -m venv .venv
```

Activate the environment on macOS/Linux:

```sh
source .venv/bin/activate
```

Or on Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Then install dependencies and launch:

```sh
python -m pip install -r requirements.txt
python -m streamlit run ai_jobs_dashboard/app.py
```

Open **http://localhost:8501**. Stop the server with **Ctrl+C**. No API keys, database, model download, or notebook execution are needed. If port 8501 is occupied, add `--server.port 8502` and open the printed URL.

If you downloaded the ZIP, extract it and open a terminal in the extracted repository directory before creating the environment. If `python3.12` is unavailable but `python` or `python3` is Python 3.12, use that executable instead.

## Dashboard navigation

- **Overview:** eight compact finding cards, risk-score distribution, and hiring-label balance.
- **Profiles:** filters, visible group sizes and score spread, salary distributions.
- **Skills:** listed skill frequencies and upskilling shares.
- **Evidence:** statistics, model baselines, train/test comparison, signed importance, and optional clusters.
- **Methods & data:** source lineage, definitions, model parameters, searchable profiles, and CSV exports.

The Financial Light interface uses navy accents, locally bundled Inter fonts, a thin course banner, and native tabs. Overview charts sit in compact BI panels, with definitions available from Metric guide. Long charts are paginated; detail tables and secondary views open on demand to reduce page scrolling.

Profile filters persist across exploration pages. Blank filter fields include all values. Overview and Evidence always retain the full-file/original evaluation scope. Table downloads follow filters, search, and selected columns; statistical downloads retain full-file scope.

## Repository contents

| Path | Contents |
| --- | --- |
| `ai_jobs_dashboard/` | Streamlit application, bundled CSVs, charts, audit reports, screenshots, and tests |
| `project_review/analysis/` | Original cleaning and EDA notebooks, raw/clean data, dictionary, and notebook text extracts |
| `project_review/modeling/` | Original modeling notebook, exported metrics/figures, and saved model |
| `source_archives/` | Team source ZIPs; analysis archive cleaned of macOS metadata |
| `.streamlit/config.toml` | Theme and server configuration used when launching from the repository root |
| `docs/dashboard-checks.yml` | Optional GitHub Actions test-workflow template |

The analysis ZIP excludes macOS metadata; its AI jobs notebooks and datasets retain identical contents. The dashboard's source data and exported results are bundled and require no live services. Original notebooks are preserved as supplied and may need separate dependencies or relative-path adjustments to rerun.

## Verification

From the activated repository environment:

```sh
cd ai_jobs_dashboard
python -m unittest -v test_dashboard.py
```

An optional Actions configuration is provided at `docs/dashboard-checks.yml`. To enable it later, place it at `.github/workflows/check-dashboard.yml` using a GitHub login with workflow permission. It is currently a template, not an active CI workflow.

The 11 checks cover source totals and boundaries, filter intersections and persistence, small-group warnings, statistical calculations, signed importance, navigation, and searchable selected-column data. Browser checks additionally verified desktop/narrow layouts and a filtered CSV download. See the [dashboard README](ai_jobs_dashboard/README.md), [BIE audit](ai_jobs_dashboard/BIE_INSIGHT_AUDIT.md), and [adversarial review](ai_jobs_dashboard/DASHBOARD_ADVERSARIAL_REVIEW.md).

## Deployment and teammate access

The application uses **Streamlit Community Cloud**. See [DEPLOYMENT.md](DEPLOYMENT.md) for the exact entrypoint, Python version, sharing configuration, deployment status, and update process. This repository is public, so teammates can clone it without a GitHub invitation. The committed dependencies were also installed in a fresh Python 3.12 environment, where all 11 tests passed.
