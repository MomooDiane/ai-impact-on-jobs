# Independent adversarial review: AI & the Future of Work dashboard

**Scope.** Read-only review of `app.py`, `analytics.py`, bundled CSVs and model-result figures, README, tests, and the extracted modeling/EDA/cleaning notebook review text. I recomputed basic source-data ranges and class shares. The committed `dashboard-preview.jpg` (1085×848) was inspected. A fresh browser attachment to the running app was blocked by the desktop app's network-policy requirement, so responsive behavior is not claimed as newly verified; the parent also reported seeing the app in a 512px-wide side panel. This review does not repeat the separate insight inventory.

## Confirmed issues

### P1 — Initial view is crowded, and key KPI text is visibly clipped

The saved preview shows the default sidebar expanded with every value selected in each multiselect; country and industry pills already fill most of the visible sidebar, with more filters continuing below the fold. In the same 1085px-wide image, the four KPI cards truncate their labels and the median salary value (`$127,...`). This is visible in [dashboard-preview.jpg](<dashboard-preview.jpg>). The cause is the five all-selected multiselects at [app.py:80](<app.py#L80>), combined with four fixed metric columns and long labels at [app.py:62](<app.py#L62>). On a narrow embedded panel, that steals the first screen from the actual findings and makes the numbers harder to scan.

**Fix:** Start with a compact filter area (collapsed or grouped), label the untouched state as “All profiles,” and offer a small number of high-value filters before advanced filters. Reduce the KPI row to two or three short, high-value metrics, or let it reflow at narrow widths. Verify at both desktop and the 512px embedded width.

### P1 — Small groups can be ranked without a group-level stability cue

The Job Explorer defaults to a minimum group size of 10 at [app.py:155](<app.py#L155>). The only sample-size warning is based on the total filtered population being under 30 at [app.py:115](<app.py#L115>); a large filtered population can therefore show groups of 10–29 in a sorted risk ranking with no uncertainty display. The chart exposes group counts only on hover at [app.py:162](<app.py#L162>). A viewer can read small differences as a stable occupational ranking even when the group means are noisy.

**Concrete reproduction:** filtering Country to Canada leaves 285 profiles, so the total-sample warning does not appear. All 18 occupations shown meet the default minimum but have only 10–24 profiles. Prompt Engineer ranks at mean risk 0.590 with n=10, while Financial Analyst is 0.347 with n=15. This illustrates the presentation risk from small groups; it is not evidence of a real-world occupational effect.

**Fix:** Put `n` directly beside each category, add intervals or a distribution view, and flag/suppress low-count rank ordering at the group level. Keep the global warning, but make it specific to the group being interpreted.

### P2 — Headline question implies an observed AI effect the data cannot establish

The hero asks “How does AI reshape the job landscape?” at [app.py:103](<app.py#L103>), while Methods & Data correctly says provenance is unconfirmed and the snapshot cannot establish AI's causal impact at [app.py:275](<app.py#L275>). The dataset contains risk estimates, 2026 labels, and 2030 projections, not observed changes in employment caused by AI. The cautionary note is present but appears after a causal-sounding title.

**Fix:** Frame the title around what is actually measured, such as “What do these job profiles show about risk, demand, and skills?” Keep the limitations adjacent to the first chart and state the source-data unit (“profile”) there too.

### P2 — Inferential p-values lack a clear population/sampling interpretation

Methods presents six full-file hypothesis tests, including a job-title ANOVA p-value, and notes that the p-values are unadjusted at [app.py:283](<app.py#L283>). The computations in [analytics.py:59](<analytics.py#L59>) are standard one-way ANOVA, chi-square, and Pearson tests. However, the provenance and generation method are explicitly unknown, and notebook review text describes flat numeric distributions and unusually balanced categories as evidence that the data may be synthetic. Without a defined sampling frame, conventional inferential p-values do not support claims about real workers or labor markets. The dashboard avoids overt causal language in the methods note, but the table still presents inferential statistics without an in-table warning about their limited interpretation.

**Fix:** Label these as exploratory diagnostics of this file, state that inference beyond the supplied records is unsupported until the data-generating/sampling process is known, and show effect sizes with uncertainty or distribution plots before emphasizing p-values. If groupwise significance remains a core purpose, pre-specify the tests and explain the multiple-test strategy.

## Design opportunities

- **Make the first screen answer a clear question.** The Overview's first row is generic dataset metrics; its main “central finding” is a model-evaluation conclusion. A compact “What the file says / what it cannot say” summary could lead, followed by risk distribution, demand, and a small set of evidence-backed observations. Avoid promoting tiny between-group differences as takeaways.
- **Make score units consistent.** Risk and demand are 0–1 scores, while `Job_Growth_2030` is projected growth percentage (−10% to 45%) according to the [data dictionary](<data/data_dictionary.csv>). Current captions/tooltips mostly explain risk, and the group comparison table labels projected growth as percent. Use explicit labels such as “risk score (0–1)” and “projected growth (%)” everywhere and avoid converting a score to a probability unless the source establishes calibration.
- **Treat cluster names as labels, not facts about jobs.** The dashboard appropriately renames “Safe, lower-paid” to “Lower-risk, lower-paid,” but keeps “At-risk, lower-paid” at [app.py:267](<app.py#L267>). Given unvalidated risk scores and a weak silhouette, neutral names based on measured dimensions would avoid turning algorithmic bins into judgments about occupational safety.
- **Separate filter scope visually.** The scope text correctly says model metrics and methods stay fixed while sidebar filters do not apply at [app.py:107](<app.py#L107>). Give fixed-scope views a more persistent banner or hide/disable irrelevant filters there; the sidebar otherwise presents one global population control even on views it cannot change.
- **Improve the data table workflow.** Methods offers a searchable full-width 42-column table and downloads at [app.py:292](<app.py#L292>). Let readers choose a few columns and make the table's current filter/search scope and row count persistently visible; this will reduce horizontal scanning and clarify why a downloaded table differs from the statistical-results file.
- **Add accessible chart summaries.** Charts rely on visual marks and hover details for group counts; the text captions are useful but do not summarize the main pattern or every group. Add concise text equivalents and ensure keyboard/screen-reader users can access values without hover. Avoid relying on color alone when distinguishing categories.

## Checks that passed, and what remains open

- Internal values cross-check: the source file has 3,000 rows, risk scores from 0.05 to 0.95, mean 0.50291, and nearly balanced hiring labels (Growing 33.67%, Stable 33.67%, Declining 32.67%). The dashboard's stated counts, risk mean, classification accuracy, confusion-matrix diagonal (195/600 = 32.5%), score boundaries, and model metrics are consistent with the supplied files/notebook outputs. The classification chart includes the supplied most-common baseline; its separate 1/3 line is explicitly labeled uniform chance. I found no confirmed arithmetic or filter-intersection defect in the reviewed code.
- `filter_data` uses an intersection across selected dimensions and empty selections intentionally return zero rows. `skill_summary` computes profile-level shares, and its caption correctly notes that multi-label shares can exceed 100% in total. Existing unit/AppTest checks cover these paths, but they do not catch visual truncation, group-level uncertainty, or interpretation risks.
- **Unresolved:** dataset origin, collection/simulation method, intended population, construction/calibration of risk and demand scores, meaning/source of hiring labels, and whether salary values were converted consistently before being recorded as USD. The current app is appropriately candid that provenance is unconfirmed; these questions cannot be answered from the bundled artifacts.
- **UI verification limit:** direct attachment to the existing browser tab returned “Browser attachment requires a network policy.” The visual finding above is grounded in the saved preview artifact; a fresh desktop/narrow responsive pass remains outstanding.

## Recommended redesign, in priority order

1. **Lead with a plain-language scope statement and a small number of evidence-backed takeaways.** Name the unit (profile), the unconfirmed provenance, and the fact that scores/projections are not observed impacts or personal probabilities.
2. **Reduce the initial controls and make the page work at narrow widths.** Keep the current helpful filter-scope note, but collapse advanced filters and simplify/reflow the KPI row. Test desktop and 512px widths.
3. **Make comparisons honest at the group level.** Show sample sizes beside groups, flag small groups, and display distributions or uncertainty instead of treating a sorted mean chart as a definitive ranking.
4. **Place evaluation context next to every inference.** Keep baseline performance prominent, make model outputs clearly descriptive of this data, and label the statistical evidence exploratory until the sampling/data-generation method is established.
5. **Finish with accessible exploration and reproducibility.** Provide text summaries for charts, selectable table columns, clear download scopes, and a short provenance/metric manifest that links each displayed number to its supplied source artifact.
