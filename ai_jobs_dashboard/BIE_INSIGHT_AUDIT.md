# BIE audit: dashboard evidence and visualization inventory

Prepared 15 December 2026. Scope: analysis and design recommendations only; dashboard implementation was not edited.

## Executive judgment

This is worth showcasing as a complete analytical workflow and an honest example of weak predictive performance. The defensible story is **“Explore the supplied profiles, then see what the statistical and model evidence can support.”** It is not an evidence base for forecasting real job losses, ranking safe careers, or recommending training investments. The strongest insight is the mismatch between seemingly informative attributes and poor held-out prediction. An effective landing page should expose that result and the source limitation before users interpret occupational rankings.

Priority meanings: **core** = prominent in the dashboard story; **supporting** = an explanatory drill-down; **optional** = useful only if space or audience warrants; **exclude** = misleading or irrelevant in the proposed form. Every item below states a source, calculation, scope/limitations, visualization, and usable takeaway.

## Sources and verification

Source abbreviations below resolve to these repository-relative paths. Notebook cell numbers are zero-based, matching the JSON `cells` array and the supplied `.review.txt` extracts.

| Key | Repository-relative source |
|---|---|
| RAW | `../project_review/analysis/Data_Science_Final_Project/AI_Impact_on_Jobs_Data_Cleaning/data/AI_Impact_on_Jobs_2030.csv` |
| CLEAN | `../project_review/analysis/Data_Science_Final_Project/AI_Impact_on_Jobs_Data_Cleaning/data/clean_data.csv` |
| DICT | `../project_review/analysis/Data_Science_Final_Project/AI_Impact_on_Jobs_Data_Cleaning/data/data_dictionary.csv` |
| CLEANING | `../project_review/analysis/Data_Science_Final_Project/AI_Impact_on_Jobs_Data_Cleaning/notebooks/01_cleaning.ipynb` |
| EDA | `../project_review/analysis/Data_Science_Final_Project/AI_Impact_on_Jobs_Data_Cleaning/notebooks/02_EDA.ipynb` |
| ML | `../project_review/modeling/notebooks/03_modeling.ipynb` |
| REG | `../project_review/modeling/data/model_results_regression.csv` |
| CLF | `../project_review/modeling/data/model_results_classification.csv` |
| IMP-R | `../project_review/modeling/data/feature_importance_regression.csv` |
| IMP-C | `../project_review/modeling/data/feature_importance_classification.csv` |
| CLUST | `../project_review/modeling/data/cluster_profiles.csv` |
| MODEL | `../project_review/modeling/app/model.joblib` |
| FIGURES | `../project_review/modeling/figures/` (`regression.png`, `confusion_matrix.png`, `feature_importance.png`, `elbow.png`, `clusters.png`) |
| APP | `./app.py` |
| ANALYTICS | `./analytics.py` |
| F1 | Unrelated Formula 1 notebook reviewed during the audit; subsequently removed from the repository and source ZIP. |

I read the cleaning, EDA and modeling notebook code, narrative and saved text outputs; inspected the unrelated F1 notebook for scope; reviewed all seven dashboard CSVs and their source equivalents, the dashboard calculation code and README, and visually checked the supplied confusion matrix. Model contract details come from ML cells 5 and 24–25; the serialized version was additionally checked in the artifact bytes without loading it.

Independent checks recomputed all descriptive figures below, the six EDA tests and their effect sizes. The original 20 raw columns are exactly equal to the corresponding CLEAN columns; no source risk values were changed. CLEAN has no nulls, duplicate rows or duplicate IDs. The 18 binary skill-column sums equal `Skill_Count` on every row. All seven dashboard CSV copies are byte-for-byte equal to their corresponding project source files. Model metrics were cross-checked between notebook outputs and CSVs, not reproduced by retraining. Clustering was not rerun. Model/cluster outputs should retain this distinction from independently recomputed descriptive statistics.

## 1. Core and descriptive insight inventory

### 1. Dataset coverage — CORE

- **Source:** RAW/CLEAN, `Employee_ID`, `Job_Title`, `Industry`, `Country`; CLEANING cells 1, 10, 18.
- **Calculation/specification:** 3,000 profile rows; 20 occupations; 10 industries; 10 countries; 20 raw columns expanded to 42. Each profile receives equal weight in current aggregations.
- **Scope and limitations:** A unique ID supports calling rows “profiles,” but does not establish that they are surveyed real employees. Counts are sample coverage, not employment counts or market shares. No collection dates, sample design, weights or geographic representativeness are supplied.
- **Visualization/interaction:** A compact coverage strip (3,000 profiles · 20 occupations · 10 countries), plus filtered N/total N and a definition tooltip. Coverage counts should recompute with filters; full-source size should remain explicit.
- **Takeaway:** “Explore 3,000 supplied profiles across 20 occupations and 10 countries.”

### 2. Risk source and meaning — CORE, before the first risk chart

- **Source:** RAW `AI_Replacement_Risk`; CLEANING cells 1, 13, 15; ML cells 7 and 24.
- **Calculation/specification:** Risk is already present in RAW, observed range 0.05–0.95, 91 distinct values. Full mean 0.502910, median 0.50, SD 0.261293. Cleaning preserved it; the ML model uses it as a target. No formula, assessment procedure, labeling method, calibration evidence, observed displacement outcome, source URL or generation script is in the reviewed files.
- **Scope and limitations:** DICT calls it an estimated chance of replacement, but that wording is not evidence it is a calibrated probability. Model predictions, supplied scores and computed group averages are three separate quantities. Uniform-looking distributions suggest possible synthetic generation; they do not prove it or identify the generator.
- **Visualization/interaction:** A short persistent source note: “Supplied risk score; original estimation method undocumented.” Label axes “Supplied AI risk score (0–1).” Use a mean KPI rounded to 0.503 or a 0–100 score of 50.3/100, with unit conversion stated. A source/details expander can explain lineage RAW → CLEAN → grouped mean.
- **Takeaway:** “The dashboard summarizes supplied scores; how those scores were originally estimated is undocumented.”

### 3. Risk distribution and derived bands — CORE

- **Source:** CLEAN `AI_Replacement_Risk`, `Risk_Group`; CLEANING cell 15.
- **Calculation/specification:** `pd.cut(..., bins=[0, .35, .65, 1], labels=['Low','Medium','High'], include_lowest=True)` is right-closed. Low ≤0.35: 1,007 (33.57%); Medium >0.35 and ≤0.65: 990 (33.00%); High >0.65: 1,003 (33.43%). Within supplied domain, minimum score is .05. Exactly .35 occurs on 34 rows and belongs to Low; exactly .65 occurs on 31 rows and belongs to Medium.
- **Scope and limitations:** Bands are project-defined thresholds, not externally validated risk classes. The dictionary says “Low <0.35,” which disagrees at .35; follow code. Group means necessarily differ by risk band because the band is derived from the score; this is not a discovery.
- **Visualization/interaction:** Histogram with consistent bins, boundary lines at .35/.65 and counts/percentages in hover; adjacent small three-band distribution bar if needed. If histogram bins straddle thresholds, do not stack two band colors within one ambiguous bin: align bin edges with thresholds or use one fill and boundary annotations. Keep full 0–1 x range.
- **Takeaway:** “The supplied scores are spread across the range, with roughly one-third of profiles in each project-defined band.”

### 4. Occupational risk averages — SUPPORTING

- **Source:** CLEAN `Job_Title`, `AI_Replacement_Risk`; EDA cells 26–28, 35, 43–46.
- **Calculation/specification:** Arithmetic mean within each occupation. DevOps Engineer .569013 (n=152); Cloud Architect .563876 (n=129); UX Designer .460443 (n=158); Data Scientist .470263 (n=152). Highest–lowest mean gap .108570 score units. Group counts range 124–164.
- **Scope and limitations:** Sample rankings do not establish real occupational exposure; rank order is uncertain. Omnibus ANOVA is not evidence every high/low pair differs; effect size is small (see statistical section). Group selection using Risk_Group conditions on the outcome and can mechanically change these rankings.
- **Visualization/interaction:** Sorted horizontal dot plot of means on 0–1 with full-data mean reference, visible n and optional descriptive spread/SE. If showing 95% intervals calculated from SD/√n, state they rely on an independent random-sample model unsupported by known provenance; they are not population-valid guarantees. A two-occupation comparison should show full distributions and n rather than just rank. Minimum-n control and muted small-n groups.
- **Takeaway:** “Occupation means range from 0.460 to 0.569 in this sample; the overall occupation association is small.”

### 5. Industry and country risk comparisons — SUPPORTING, not separate headline rankings

- **Source:** CLEAN `Industry`, `Country`, `AI_Replacement_Risk`; EDA cells 29–35, 44.
- **Calculation/specification:** Industry means .475238 Healthcare (n=273) to .530484 Finance (n=310). Country means .484944 Singapore (n=267) to .526367 Pakistan (n=300). Country coverage n=267–347; industry n=273–335.
- **Scope and limitations:** Narrow ranges and overlapping individual distributions do not establish safer sectors or countries. No country inferential test was supplied. Salary values are USD fields without purchasing-power/currency-year normalization.
- **Visualization/interaction:** Reuse one dimension selector (occupation / industry / country) in the mean dot plot, with n in hover. A map would imply geographic meaning and consume space without strengthening this evidence; prefer a bar/dot comparison. Always label full-sample reference versus filtered reference.
- **Takeaway:** “Mean supplied scores differ little across the represented industries and countries.”

### 6. Salary level and spread — SUPPORTING

- **Source:** RAW/CLEAN `Average_Salary_USD`; DICT; EDA cells 36–40.
- **Calculation/specification:** Supplied yearly salary field: mean $126,641.75; median $127,660.50; min $30,221; max $219,998. Q1 $77,262; Q3 $174,811.75. Education medians: High School $129,385; Bachelor $129,346; Master $126,806.50; PhD $125,775. Risk-band medians: Low $127,212; Medium $132,479.50; High $125,488.
- **Scope and limitations:** A profile field named “Average Salary” is not a labor-market salary survey. Its precise aggregation grain, price year and source are unknown. Median of profile salary values should be labeled accordingly. Education means/medians close together do not prove education has no salary effect in real life.
- **Visualization/interaction:** One salary distribution view with selector education / risk band / occupation; boxplots with n and median hover, ordered categories, USD/year axis. Show median, not mean, as the main typical salary KPI. Avoid rendering the same salary story in multiple panels.
- **Takeaway:** “The supplied salary distributions overlap substantially across education levels and risk bands.”

### 7. Future demand and projected growth — OPTIONAL descriptive drill-down

- **Source:** RAW/CLEAN `Future_Demand_Score`, `Job_Growth_2030`; DICT; EDA cells 18, 23, 50.
- **Calculation/specification:** Future-demand mean .601203, median .60, range .20–.99. Projected-growth mean 17.2383, median 17, range −10 to +45; DICT describes growth units as percent. Growth values are already percentage numbers, so 17 must display as 17%, not 1,700%. No base year, projection method, uncertainty interval or actual future outcome is documented.
- **Scope and limitations:** Do not interpret 17.2% as a verified forecast of total job creation. Averaging profile growth percentages is not aggregate employment growth without employment weights and baseline quantities. 2026 and 2030 columns are different supplied attributes, not a time series.
- **Visualization/interaction:** Histogram with zero line for growth, or demand/growth columns in the occupation comparison table. Occupation risk-versus-demand scatter is possible but currently low-information: group means cluster tightly, and bubble size + salary color + two scores burdens interpretation. Prefer a selectable pairwise view with N and clearly stated aggregation; no “safe opportunity” quadrant labels.
- **Takeaway:** “These are supplied future-work indicators, whose forecasting methods are undocumented.”

### 8. Hiring-trend composition — CORE sample context

- **Source:** CLEAN `Hiring_Trend_2026`; EDA cells 41, 47; ML cell 11.
- **Calculation/specification:** Growing 1,010 (33.67%); Stable 1,010 (33.67%); Declining 980 (32.67%).
- **Scope and limitations:** Counts describe labels attached to profiles. They are neither numbers of vacancies nor observed growth rates. Tied majority classes mean “most common” is not a unique overall label. Labels carry a year but no monthly/annual observations.
- **Visualization/interaction:** Three simple bars with n and shares, fixed order and accessible colors. Use “Hiring labels in this dataset,” not “The job market is growing.” Filtered share denominator must be selected profiles.
- **Takeaway:** “The three hiring labels are nearly balanced, setting a roughly one-third accuracy baseline.”

### 9. Skill requirements — SUPPORTING, suitable for hands-on exploration

- **Source:** CLEAN `Required_Skills`, 18 `Skill_*` fields, `Skill_Count`; CLEANING cell 15; ANALYTICS `skill_summary`.
- **Calculation/specification:** Split comma-separated lists, strip separating whitespace, flag membership. There are 18 distinct skills and 13,521 total skill listings. Mean 4.507 listed skills/profile; 3–6 per profile (counts 749, 754, 724, 773 respectively). Cloud Computing 785/3,000=26.17%; Leadership 778=25.93%; Communication and Cybersecurity 776 each=25.87%; Docker 703=23.43%. All skill frequencies lie in a narrow 23.43%–26.17% interval.
- **Scope and limitations:** Listings are requirements, not measured worker proficiency, shortages, job-posting volume or future market demand. Profiles can have several skills, so percentages sum to 450.7%, not 100%. Close rankings should not be exaggerated. No duplicate skill names occur within the observed profiles; for future data, deduplicate profile-skill pairs before aggregating.
- **Visualization/interaction:** Horizontal bars showing share of selected profiles; text/hover includes count and denominator. Top-N selector, skill search and optional occupation selector. If adding occupation × skill heatmap, use within-occupation shares and display group n, rather than raw counts dominated by occupation size. Avoid donut charts for overlapping skill sets.
- **Takeaway:** “Skills are listed at broadly similar frequencies; Cloud Computing appears in about 26% of supplied profiles.”

### 10. Upskilling indicator and automation — SUPPORTING

- **Source:** CLEAN `Upskilling_Needed`, `Automation_Level`; ANALYTICS `skill_summary`; APP Skills view. This cross-tab is a dashboard-derived descriptive extension, not a statistical finding supplied by EDA.
- **Calculation/specification:** Yes 1,489/3,000=49.63%. By automation: Low 495/1,037=47.73%; Medium 503/1,011=49.75%; High 491/952=51.58%. Selected-skill upskilling rate = Yes profiles listing skill / all selected profiles listing skill.
- **Scope and limitations:** Flag assignment method is unknown. Difference of 3.84 percentage points between high and low automation is descriptive; no test or causal inference is established by this chart. It does not identify which course or skill a profile needs.
- **Visualization/interaction:** A single Yes-share dot/bar per automation group (simpler than displaying redundant Yes/No stacks), 0–100% axis and n. If using 100% stacked bars, label Yes segments and distinguish an empty category from a 0% rate. Skill drill-down can compare with selected-population rate, labeled as association.
- **Takeaway:** “About half of profiles are flagged for upskilling at every automation level.”

### 11. Other profile parameters — OPTIONAL filters/context; EXCLUDE as headline findings

- **Source:** RAW/CLEAN; CLEANING cells 7, 10, 13; EDA cells 18–23.
- **Calculation/specification:** Experience 0–25 years (mean 12.383); work hours 30–60 (mean 44.773); performance 2–5 (mean 3.51464); satisfaction 1–5 (mean 3.02617). Remote: Hybrid 1,011, Yes 1,003, No 986. Company size: Medium 1,025, Enterprise 990, Startup 985. AI tool usage: Low 1,033, Moderate 953, High 1,014. Education: High School 727, Bachelor 782, Master 712, PhD 779. Automation: Low 1,037, Medium 1,011, High 952.
- **Scope and limitations:** Scales have no documented validation. Category balances and flat numeric distributions provide context, not proof of independence or evidence of real workplace conditions. A page full of eight histograms and ten count charts buries the central message.
- **Visualization/interaction:** Selectable “Profile composition” chart and expandable data dictionary. Use original ordinal order for education, automation, AI use. Offer optional advanced filters only when a user needs them; avoid adding all as persistent sidebar controls.
- **Takeaway:** “The dataset covers a balanced mix of profile attributes; these attributes show little useful predictive signal in the tested models.”

## 2. Statistical findings and their effective presentation

All tests below use all 3,000 CLEAN rows. Sources: EDA cells 43–50; independently recomputed with SciPy and ANALYTICS `statistical_evidence`. ANOVA effect sizes and Cramér’s V were added during verification; they are not supplied notebook results.

| Candidate and priority | Verified calculation | Recommended visualization and interaction | Scope, limitations and safe takeaway |
|---|---|---|---|
| Occupation association — CORE evidence, supporting chart | One-way ANOVA risk by 20 job titles: F(19,2980)=1.816899, p=.0163864; η²=SS_between/SS_total=.011452, approximately 1.15% of observed risk variation | An evidence card next to occupation means: “Small association; 1.15% of sample variance.” Expand for F, df, p and method; avoid a large green “significant” badge | Only an unadjusted omnibus test. Does not establish causes, meaningful career differences or specific pairwise differences. “Occupation explains a small share of variation under this descriptive grouping.” |
| Industry association — SUPPORTING | F(9,2990)=1.370238, p=.195802, η²=.004108 (~0.41%) | Same evidence card format; shared detailed statistical table | Failure to reject does not prove equal risk. “No clear industry mean difference was detected by this test.” |
| Education and salary — SUPPORTING | F(3,2996)=.865362, p=.458298, η²=.000866 (~0.087%) | Boxplot plus compact evidence caption; only show full test details on request | ANOVA tests means, not medians; assumptions and sample provenance limit inference. “This sample does not show clear salary-mean differences by education.” Do not repeat EDA’s “Education doesn’t raise salary.” |
| Automation and hiring labels — SUPPORTING, useful missing chart in current app | Cross-tab rows Low: Declining 322, Growing 355, Stable 360; Medium: 340,333,338; High:318,322,312. χ²(4)=2.120560, p=.713596; V=√[χ²/(N×min(r−1,c−1))]=.018800 | 100% stacked hiring composition bars by ordered automation level; hover raw n, row n and %. Optional switch to counts. Caption with V and test result | Expected counts are sufficiently large for this χ² approximation; independence/representativeness remain unverified. “Hiring-label composition is similar at each automation level.” This is directly tied to the original research question and is more valuable than a second generic salary scatter. |
| Risk versus salary — SUPPORTING | Pearson r=−.00671437, p=.713162 | Optional scatter with transparency or 2D binned density; r and n in a small caption. Fixed risk range 0–1, USD units | Near-zero linear correlation does not exclude nonlinear relationships. “Risk scores and supplied salaries show almost no linear association here.” |
| Risk versus projected growth — SUPPORTING, omitted from current visual story | Pearson r=.00488658, p=.789054 | Relationship selector (“salary / projected growth / demand”) in a single scatter/density panel; projected-growth axis −10 to +45 percent, zero reference line | Projected growth is a supplied estimate. “Higher risk scores do not coincide with lower projected-growth values in this sample’s linear comparison.” |
| Full numeric correlation pattern — CORE analytical finding, supporting detailed figure | Pearson matrix on the eight original numeric fields; largest off-diagonal absolute r=.0544552, future demand vs growth. Experience–demand r=−.047494; risk–experience r=−.033668; risk–demand r=.007761 | Small takeaway card “All pairwise numeric correlations have |r|<.055.” Detailed annotated diverging heatmap with fixed −1 to +1 range, zero midpoint, readable field labels. Selector for a pair to inspect raw data | These are 28 pairwise linear comparisons, not a test of all dependence. Do not say “none are related” or “no model can ever predict.” The EDA’s original `vmin=1,vmax=1` heatmap is invalid; rebuild it, as current APP already does. |

**Multiplicity:** The six reported hypothesis tests are unadjusted. If treated as one family, Bonferroni threshold is .05/6=.008333. The smallest p (.0163864) becomes .0983186 under Bonferroni and Holm at the first step; none rejects at .05. This is a sensitivity analysis, not a retrospective declaration that one correction is the only valid analysis plan. If treating only the three ANOVAs as a family, the threshold is .016667 and the job-title test narrowly survives; therefore explicitly define the family. No preregistered family or pairwise post-hoc testing is supplied. All inference depends on assumptions, including independence; unknown data generation is a stronger limitation than a single p-value.

Do not make users read p-values to find the meaning. Pair each selected chart with one sentence describing magnitude and scope. Keep the complete results table in Methods as an auditable supporting artifact.

## 3. Machine-learning evidence inventory

### 12. Regression versus the mean baseline — CORE

- **Source:** ML cell 7; REG fields `Train R²`, `Test R²`, `MAE`, `RMSE`, `5-fold CV R²`; FIGURES `regression.png`.
- **Calculation:** 80/20 split, random state 42, 2,400 training and 600 test rows. Baseline uses the training target mean. Exported metrics are rounded to three decimals:

| Model | Train R² | Test R² | MAE | RMSE | 5-fold CV R² |
|---|---:|---:|---:|---:|---:|
| Mean baseline | .000 | −.000 | .226 | .260 | −.005 |
| Linear Regression | .030 | −.006 | .224 | .260 | −.024 |
| Random Forest | .612 | −.003 | .225 | .260 | −.017 |
| Gradient Boosting | .221 | −.024 | .227 | .263 | −.042 |

- **Scope and limitations:** R²=1−SSE/SST uses test-set target mean in the denominator; its zero reference is not exactly the train-mean DummyRegressor prediction. “−.000” is rounded, not exact zero. RF does not improve test R²/RMSE; Linear Regression has slightly lower reported MAE (.224 vs .226), so “no metric ever improves” overstates the evidence. No uncertainty intervals or fold-level scores were exported; cannot establish all algorithms are equivalent. This evaluation tests a specific set of pipelines on this dataset, not all possible predictive approaches.
- **Visualization/interaction:** Prominent baseline comparison card and horizontal test R² dot plot with zero reference, followed by a train/test dumbbell plot revealing RF’s .612→−.003 gap. Metric toggle for R²/MAE/RMSE with “higher/lower is better” text. Use a detailed table for audit, not as the only narrative. Actual-versus-predicted supplied image is supporting; it is static and refers to original holdout only.
- **Takeaway:** “The tested models did not improve held-out R² over the mean baseline; RF’s strong training score did not transfer to unseen rows.”

### 13. Validation and model parameters — SUPPORTING specifications

- **Source:** ML cells 5, 7, 11, 15, 18, 24.
- **Definition:** Regression KFold(5, shuffle=True, random_state=42); classification StratifiedKFold(5, shuffle=True, random_state=42). CV is called on full X/y, separately from the 80/20 holdout, with preprocessing fitted within each fold pipeline. It is not CV confined to the 2,400 training rows, nor nested CV. RF regressor 200 trees, min_samples_leaf=5; GradientBoostingRegressor otherwise defaults with seed 42; LinearRegression defaults. RF classifier 300 trees, min_samples_leaf=5; LogisticRegression max_iter=1000; seeds 42 where supplied. RF n_jobs=−1.
- **Scope and limitations:** Full-data CV folds include rows that also serve as the separate holdout; the two summaries are not independent corroborating experiments. No hyperparameter search, test-confidence intervals, fold SDs or external validation is supplied. Using each target as an input to the other task assumes those indicators would actually be known when predicting.
- **Visualization/interaction:** Expandable “How evaluated” panel with a simple 2,400/600 split strip and separate CV strip, model dropdown for parameters. Keep n_estimators and seeds out of landing-page KPIs. Show holdout and CV as distinct evaluations.
- **Takeaway:** “Repeated splits also produced weak scores, within this dataset and these tested pipelines.”

### 14. Hiring classification and baselines — CORE

- **Source:** ML cells 11–13; CLF; `confusion_matrix.png`.
- **Calculation:** Stratified 80/20 split, random state 42. Baseline accuracy .337, macro F1 .168, CV accuracy .337. Logistic Regression .333/.329/.325. Random Forest .325/.322/.332. RF correct 195/600; majority baseline approximately 202/600 based on rounded .337. Uniform random baseline =1/3. RF one-sided binomial test against 1/3 gives p=.682 (does not test RF directly against the majority classifier).
- **Scope and limitations:** Learned models predict several classes and therefore have higher macro F1 than a constant classifier; they do not have higher accuracy. Macro F1 averages per-class F1 equally, rewarding class coverage. State task objectives instead of declaring the baseline uniformly better or worse. No fitted classifier is exported for new interactive predictions.
- **Visualization/interaction:** Baseline-centered horizontal accuracy bars/dots, explicit majority baseline and optional uniform-chance reference; metric toggle accuracy/macro F1; full 0–100% axis. Lead with the result “32.5% vs 33.7% baseline,” then allow confusion-matrix drill-down.
- **Takeaway:** “The RF hiring classifier was correct on 32.5% of held-out profiles, below the 33.7% majority-class baseline; macro F1 improved class coverage but accuracy remained weak.”

### 15. Confusion matrix and class-specific weakness — SUPPORTING

- **Source:** ML cell 12; FIGURES `confusion_matrix.png`, visually verified against APP transcription.
- **Calculation:** Rows actual and columns predicted in order Growing / Stable / Declining: `[[77,68,57],[74,69,59],[77,70,49]]`. Row supports 202,202,196. Diagonal sum 195. Recall Growing 77/202=38.12%; Stable 69/202=34.16%; Declining 49/196=25.00%. Column counts 228,207,165; model predicts Declining least often.
- **Scope and limitations:** Original holdout only, not filtered profiles or all rows; labels must retain original order. No evidence that these mistakes identify actual labor-market misclassification.
- **Visualization/interaction:** Clean annotated heatmap with counts/row-percentage toggle, fixed actual/predicted labels, per-class recall in hover. Avoid excessive grid lines from the original static figure. A row-normalized version makes the weak diagonal easier to see.
- **Takeaway:** “The model distinguishes the three hiring labels poorly, with only 25% recall for Declining.”

### 16. Permutation importance, including negative values — SUPPORTING diagnostic; EXCLUDE causal “drivers”

- **Source:** ML cell 15; IMP-R and IMP-C, all 36 rows each.
- **Calculation:** Ten test-set permutations per original input, random state 42. Importance = original score minus shuffled score. Regression scoring R²; classification accuracy. `Std` is variability across ten permutations, not a confidence interval. Largest positive regression: Performance_Score .008819 ±.003085; Years_Experience .006680 ±.005259. Regression minimum Job_Satisfaction −.007822 ±.004655. Largest positive classification Skill_Leadership .004833 ±.004113 (~0.483 accuracy percentage points); minimum Years_Experience −.017333 ±.008172 (~−1.733 points). Nine classification features have mean importance strictly below −.01, including Future_Demand_Score and Upskilling_Needed at −.0105.
- **Scope and limitations:** Negative values mean shuffling improved the measured score for this fitted weak model; they do not mean the feature protects jobs. The notebook summary “every feature below .01” hides the signed negative tail when read as “all magnitudes <.01.” APP sorts descending and displays only 12, omitting the largest negative classification values. Correlated/redundant skill count and indicators can dilute individual permutation importances. Ranking noisy means is not proof of stable ordering; SD error bars crossing zero are not formal significance tests.
- **Visualization/interaction:** Signed dot plot on a zero-centered axis, all 36 features or positive/negative toggle with full table. Show original feature names and human labels; metric units must change by task. Display mean±shuffle SD with caption. Sort by absolute value only with that rule visible.
- **Takeaway:** “Feature importances are unstable diagnostics of weak models, and shuffling some inputs actually improved test accuracy.”

### 17. Prediction input contract and saved model — SUPPORTING methods; EXCLUDE personal risk checker

- **Source:** ML cells 5, 24–25; MODEL. Artifact contains scikit-learn version 1.9.1 in metadata, checked without unpickling.
- **Calculation/specification:** Both tasks use 36 original input columns. Three ordinal fields: education [High School,Bachelor,Master,PhD], automation [Low,Medium,High], AI use [Low,Moderate,High]. Regression nominal fields: Job_Title, Industry, Country, Remote_Work_Possibility, Company_Size, Upskilling_Needed, Hiring_Trend_2026. Numeric fields: Years_Experience, Future_Demand_Score, Average_Salary_USD, Job_Growth_2030, Work_Hours_Per_Week, Performance_Score, Job_Satisfaction, Skill_Count, plus all 18 Skill_* indicators. Classification removes Hiring_Trend_2026 from inputs and adds numeric AI_Replacement_Risk. Numeric StandardScaler; nominal OneHotEncoder(handle_unknown='ignore'); ordinal encoder categories explicitly ordered (unknown ordinal values are not handled as nominal unknowns).
- **Exclusions/why:** Employee_ID is an identifier; Required_Skills duplicated in indicators; Risk_Group leaks the regression target; Experience_Group and Salary_Band duplicate numeric fields. Risk_Group is also omitted from classification. This is good leakage-awareness to explain in Methods.
- **Saved contract:** Dictionary keys `model`, `features`, `categorical_options`, `defaults`, `risk_by_job`, `overall_mean_risk`, `test_r2`, `sklearn_version`. Saved model is a regression preprocessing+RF pipeline refitted on all 3,000 rows. It is not the original 2,400-row evaluated model, and no independent evaluation of that all-row artifact is supplied. Defaults use categorical modes and numeric medians; job-average fallback is rounded to 3 decimals.
- **Important default limitation:** Every binary skill has median 0, while median Skill_Count is 4. Filling all omitted inputs independently creates a profile with zero positive skill flags and count 4, an internally inconsistent combination absent from training. A future demo should construct consistent skills explicitly, validate ranges/categories, and disclose which fields are defaulted. A five-input form masks the 31 remaining assumptions.
- **Visualization/interaction:** Methods-only contract table and data-lineage diagram. If a model demo is retained later, isolate it as an educational demonstration with baseline alongside, no “safe/high risk” recommendations and no implied personal probability. Current APP wisely does not load MODEL.
- **Takeaway:** “The saved pipeline demonstrates deployment mechanics; its evaluation does not support reliable personal risk estimates.”

### 18. Clustering — OPTIONAL appendix, not a discovery headline

- **Source:** ML cells 18–22; CLUST; FIGURES `elbow.png`, `clusters.png`.
- **Calculation:** StandardScaler on AI_Replacement_Risk, Average_Salary_USD, Future_Demand_Score; KMeans n_init=10, random_state=42. Tested k=2…8; silhouette scores .246,.242,.270,.271,.286,.283,.280. k=4 chosen for explainability, not highest silhouette (k=6). Four exported profiles: n=740 risk .74 salary $77,668.31 demand .66; n=762 risk .59 salary $172,402.64 demand .40; n=741 risk .44 salary $168,517.77 demand .83; n=757 risk .25 salary $87,461.31 demand .52.
- **Scope and limitations:** KMeans partitions even a smooth cloud; modest silhouettes are not proof of meaningful market segments. Cluster differences on the same three variables used to construct them are expected, not independent confirmation. Row-level labels and fitted scaler/KMeans are not exported; CLEAN remains 42 columns without Cluster. Cannot filter original cluster membership from supplied artifacts. Naming based on means is descriptive; “Safe” overclaims.
- **Visualization/interaction:** If retained, compact standardized three-feature cluster-profile heatmap with raw-value hover, count bar and k-selection scores in an appendix. Avoid duplicating a large cluster scatter with an unsupported “safe” legend. Interactive membership requires explicitly reproducing and exporting row assignments; do not infer labels from rounded means.
- **Takeaway:** “Four convenient descriptive partitions were created; the results do not establish natural job types.”

## 4. Data preparation specifications worth making auditable

| Candidate and priority | Source and exact definition | Effective presentation | Limitation / takeaway |
|---|---|---|---|
| Cleaning checks — SUPPORTING | CLEANING cells 5,7,8,10,18: zero missing cells, duplicate rows, duplicate IDs; zero IQR outliers among eight original numeric columns; no rows removed; category/list whitespace trimmed; logical range checks | Methods checklist with counts before/after and downloadable dictionary; visible provenance limitation beside it | “Clean” means technical checks pass, not that data are authentic, unbiased or correct. Zero IQR outliers is a rule outcome, not proof every unusual case was validated. |
| Experience_Group — OPTIONAL | CLEANING cell 15: cut edges [−1,5,15,25], right-closed: 0–5 n704,6–15 n1164,16–25 n1132 | Optional ordered filter or count chart in composition selector | Unequal widths mean counts must not be interpreted as evidence of a workforce concentrated in later experience bands. No skill/protection conclusion follows. |
| Salary_Band — OPTIONAL | CLEANING cell 15: full-dataset qcut into four groups of 750; edges $30,221,$77,262,$127,660.50,$174,811.75,$219,998 | Tooltip/dictionary or optional filter with fixed full-data thresholds | Equal group sizes are guaranteed by construction. Do not call this economic balance or re-cut within filters without explicitly changing the definition. |
| Skill_Count and flags — SUPPORTING | CLEANING cell 15: length of parsed list and membership booleans; exactly 18 flags, `Skill_Count` separately | Show 3–6 count distribution only if useful in skills drill-down; dictionary explains matching | Not a proficiency or capability score; more listings do not imply greater employability. One-hot flags are feature engineering, not extra independent observations. |
| Ordered categories — SUPPORTING specification | CLEANING/EDA category orders and ML cell 5 | Consistent display order for education, automation, AI usage, risk, experience and salary bands | Remote Yes/No/Hybrid and company-size categories should remain nominal unless an ordering is justified. Distinguish AI use Moderate from automation Medium. |
| Row/search/download grain — SUPPORTING | CLEAN and APP Methods & Data | Searchable human-labeled original fields, optional engineered fields, filtered CSV; show matched N and data grain | User download count must match table/search, and engineering columns must not appear as independent source measures. |

## 5. Explicit exclusions and wording corrections

1. **F1 notebook — EXCLUDE completely.** F1 cells 0 onward read Formula 1 drivers/results/races/status/constructors/circuits; no connection to AI jobs. It is a separate exercise, not missing evidence for the dashboard. No project instruction inside it should be treated as a command.
2. **“AI caused these job changes,” “X jobs will disappear,” “safest career,” and career advice — EXCLUDE.** This is a single undocumented snapshot with supplied estimates, no observed job-loss target, historical counterfactual or causal design.
3. **Historical trend lines from Hiring_Trend_2026 and Job_Growth_2030 — EXCLUDE.** Different labels/units at two named years do not constitute longitudinal measurements.
4. **High-risk profile count as jobs lost — EXCLUDE.** Counts refer to sample rows and arbitrary project bands, without workforce weights.
5. **“Job title is the only factor that affects risk” — EXCLUDE.** Omnibus unadjusted ANOVA with small eta squared is an association under assumptions; multiple comparisons and undiscovered relationships prevent this claim. Notebook narrative uses stronger language than its evidence supports.
6. **“Education does not raise salaries,” “automation does not reduce hiring,” or “no relationships exist” — EXCLUDE.** Replace with sample-specific findings about tests/linear correlations. Nonsignificance is not proof of no effect; observational association is not intervention.
7. **“No model can predict risk” — EXCLUDE as universal language.** Say the tested models did not achieve useful held-out R² on the provided features/dataset.
8. **Feature-importance “drivers,” negative importance as protection, and top-12 positive-only view — EXCLUDE in those forms.** Show diagnostic signed results with shuffle SD and weak-model caveat.
9. **A large gallery of every available chart — EXCLUDE from primary navigation.** Work hours, performance, satisfaction, remote/company composition and AI tool usage are available parameters but add little substantive insight here; keep discoverable in composition/methods. Do not invent headlines merely to use every column.
10. **Cluster “Safe, lower-paid” — EXCLUDE wording.** Rename “Lower supplied risk, lower supplied salary.” Even “At-risk” should be contextualized as a high supplied-score group. Clusters are algorithmic partitions, not real-world market segments.
11. **Unmodified original correlation heatmap — EXCLUDE.** vmin=vmax=1 destroys a useful color scale. Current dashboard correctly rebuilds on −1…+1.
12. **Unlabeled mean percentage KPIs — EXCLUDE.** A score of .503 is not 50.3% of jobs replaced. Use “0.503 supplied score” or “50.3/100 supplied score.” Growth % and percentage-point differences need distinct formatting.
13. **Published source claims or proof of synthetic origin — EXCLUDE until documented.** “Synthetic-looking; origin unconfirmed” is justified; identifying a generator, Kaggle source, or formula is not.
14. **Notebook install logs, local user paths, repeated chart styling cells and model seeds as prominent content — EXCLUDE.** Retain technical parameters in reproducibility details, not dashboard insight cards.

## 6. Proposed information hierarchy and interactions

The current APP has useful scope notices, full-range score axes, small-sample warnings, empty-selection handling, baseline explanations, and correctly recomputed statistics. Preserve those strengths. Improve insight access as follows:

1. **Start here / Overview:** source limitation in one sentence; coverage strip; three evidence cards (“Risk method undocumented,” “Numeric relationships are weak,” “Models stay near baseline”). Follow with risk-score distribution and hiring-label balance. These cards describe full-data findings and must be labeled as fixed when exploration filters change.
2. **Explore profiles:** one dimension comparison (occupation/industry/country) with mean, sample size and distribution drill-down; one relationship selector (risk vs salary/projected growth/demand); salary distribution available as a selected view. Replace the current broad occupation bubbles if they do not support an immediate takeaway. Summaries of selected subgroups should have dynamic neutral text rather than fixed full-data findings.
3. **Skills & upskilling:** requirements frequency, selected skill detail, optional occupation-skill shares and upskilling Yes-share by automation. This is a descriptive engagement page; do not frame it as proven reskilling guidance.
4. **Test the evidence:** simple links/tabs for Statistics and Models. Show automation–hiring composition together with chi-square magnitude; baseline comparisons before detailed model tables; signed importance and clusters behind expandable details.
5. **Methods & data:** source lineage, column definitions, thresholds, assumptions, model contract, complete metric tables and downloads. Keep all methodology accessible but avoid making it the only place where decisive limitations appear.

Shared filters: show selected N and an easily visible reset. A Risk_Group filter is explicitly a restriction on the same outcome displayed by risk charts; flag that it truncates the score distribution. Model evaluation, original clustering and full-dataset hypothesis tests should remain fixed and say so. Current Methods & Data mixes fixed tests with filtered downloads, so label the scope separately at each section rather than only once above the page. A minimum group N=10 control is a display heuristic, not an inferential guarantee; prefer visible n and uncertainty about small subgroups over an implied reliability threshold.

Use fixed, accessible colors for concepts, readable units, short plain-language chart titles and one explanatory sentence per figure. Risk color should apply only to project bands, not to every arbitrary comparison. Horizontal dot/bar charts handle long occupation names; tables are appropriate for exact parameter and metric lookup. Avoid gauges, maps, decorative KPI deltas, pie charts for overlapping skills and zoomed axes that make weak differences look dramatic.

## 7. Suggested dashboard-ready takeaway text

- “These are supplied AI risk scores. Their original estimation method is undocumented.”
- “Occupation means span 0.460–0.569, while occupation grouping accounts for only about 1.15% of observed score variation.”
- “Every pairwise numeric correlation has an absolute value below 0.055; this describes weak linear relationships in this sample.”
- “Hiring-label composition is similar across automation levels (Cramér’s V≈0.019).”
- “About half of profiles are marked as needing upskilling; skill frequencies describe listed requirements.”
- “RF regression drops from R²=.612 in training to −.003 on the test set.”
- “The hiring classifier reaches 32.5% accuracy versus 33.7% for the majority baseline.”
- “These results demonstrate an analytical workflow; they do not establish AI’s real-world effect on employment.”
