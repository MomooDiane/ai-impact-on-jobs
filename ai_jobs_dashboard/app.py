"""Evidence-led dashboard for the team's supplied AI jobs dataset."""
import html
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from analytics import (ROOT, FILTER_COLUMNS, RISK_ORDER, EDUCATION_ORDER, NUMERIC_COLUMNS,
    HIRING_ORDER, read_data, filter_data, resolve_filter_selections, summarize_groups,
    skill_summary, statistical_evidence, automation_hiring, upskilling_by_automation)

st.set_page_config(page_title="Exploring an AI Jobs Dataset", page_icon="◈", layout="wide")
PURPLE, TEAL, GRAY = "#6554C0", "#137F77", "#6B7280"
HIRING_COLORS = {"Growing": TEAL, "Stable": PURPLE, "Declining": "#B74663"}
px.defaults.color_discrete_sequence = [PURPLE, TEAL, "#AD7415", "#4C79B5"]
LABELS = {"Job_Title": "Occupation", "Industry": "Industry", "Country": "Country",
    "Education_Level": "Education", "AI_Replacement_Risk": "Supplied risk score (0–1)",
    "Future_Demand_Score": "Supplied demand score (0–1)", "Average_Salary_USD": "Annual salary field (USD)",
    "Job_Growth_2030": "Projected growth (%)", "Automation_Level": "Automation level", "Risk_Group": "Project risk band"}
PAGES = ["Overview", "Explore profiles", "Skills & upskilling", "Test the evidence", "Methods & data"]
st.markdown("""<style>
.block-container{padding-top:1.6rem;padding-bottom:2.5rem;max-width:1360px}
h1,h2,h3{letter-spacing:-.025em}
section[data-testid="stSidebar"]{border-right:1px solid #E2E4EE}
.hero{background:#30294F;color:white;border-radius:16px;padding:22px 28px;margin-bottom:16px}
.hero .eyebrow{font-size:.8rem;letter-spacing:.12em;color:#D4C9FF;font-weight:700}
.hero h1{color:white;font-size:2rem;line-height:1.2;margin:.4rem 0}
.hero p{margin:.4rem 0 0;color:#E7E2F4}
.source-note{font-size:.92rem;color:#4B4269;margin:8px 0 18px;line-height:1.5}
.card-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,190px),1fr));gap:12px;margin:12px 0 20px}
.card{background:white;border:1px solid #E2E4EE;border-radius:12px;padding:16px;min-width:0}
.card .label{font-size:.92rem;color:#535C70;overflow-wrap:anywhere}
.card .value{font-size:1.65rem;font-weight:700;color:#30294F;margin:5px 0;line-height:1.25;overflow-wrap:anywhere}
.card .detail{font-size:.9rem;color:#535C70;line-height:1.5}
.scope{background:#EDEAF8;color:#443762;padding:10px 14px;border-radius:8px;margin:10px 0 18px;font-size:.92rem}
div[data-testid="stPlotlyChart"]{background:white;border-radius:12px}
@media(max-width:600px){.hero{padding:18px}.hero h1{font-size:1.65rem}.block-container{padding-top:4rem}.card .value{font-size:1.5rem}}
</style>""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    return read_data()

@st.cache_data
def load_table(name):
    return pd.read_csv(ROOT / "data" / name)

@st.cache_data
def evidence():
    return statistical_evidence(load_data())

def cards(items):
    content = []
    for label, value, detail in items:
        content.append(f'<div class="card"><div class="label">{html.escape(label)}</div><div class="value">{html.escape(value)}</div><div class="detail">{html.escape(detail)}</div></div>')
    st.markdown('<div class="card-grid">' + ''.join(content) + '</div>', unsafe_allow_html=True)

def scope(text):
    st.markdown(f'<div class="scope">{html.escape(text)}</div>', unsafe_allow_html=True)

def chart(fig, height=390):
    fig.update_layout(template="plotly_white", height=height, font=dict(size=14, color="#41485E"),
        margin=dict(l=12, r=20, t=40, b=50), paper_bgcolor="white", plot_bgcolor="white",
        legend_title_text="", legend=dict(orientation="h", y=-.22, x=0), hoverlabel=dict(bgcolor="white"))
    fig.update_xaxes(gridcolor="#EEF0F6", automargin=True); fig.update_yaxes(gridcolor="#EEF0F6", automargin=True)
    st.plotly_chart(fig, width="stretch", config={"displaylogo": False})

def values_table(frame, label="Read chart values"):
    with st.expander(label):
        st.table(frame)

def population_cards(frame):
    cards([("Profiles", f"{len(frame):,}", "One row per supplied profile."),
        ("Mean risk score", f"{frame.AI_Replacement_Risk.mean():.3f}", "0–1 score; original method undocumented."),
        ("Median salary", f"${frame.Average_Salary_USD.median():,.0f}", "Annual USD field; source year unknown.")])

def show_overview(full):
    st.subheader("Three findings to start with")
    stats = evidence().set_index("Question")
    corr = full[NUMERIC_COLUMNS].corr()
    largest = corr.where(~np.eye(len(corr), dtype=bool)).abs().max().max()
    cards([("Occupation differences are small", f"{stats.loc['AI risk by job title', 'Effect size']:.2%}", "Share of observed score variation accounted for by occupation grouping."),
        ("Weak linear relationships", f"Max |r| = {largest:.4f}", "Across all 28 pairs of the eight original numeric fields."),
        ("Hiring predictions stay near baseline", "32.5% vs 33.7%", "Random Forest test accuracy versus the majority-class baseline.")])
    st.caption("Full-file findings and original model evaluations; they do not establish real-world employment effects.")
    st.subheader("Scores span the range; hiring labels are nearly balanced")
    fig = px.histogram(full, x="AI_Replacement_Risk", nbins=25, labels=LABELS)
    for edge in [.35, .65]:
        fig.add_vline(x=edge, line_dash="dot", line_color=GRAY)
    chart(fig.update_xaxes(range=[0, 1]).update_yaxes(title="Profiles"), 310)
    bands = full.Risk_Group.value_counts().reindex(RISK_ORDER).rename_axis("Project band").reset_index(name="Profiles")
    bands["Share"] = bands.Profiles / len(full)
    st.write("Roughly one-third of profiles fall in each project-defined band. Thresholds are descriptive choices, not validated risk classifications.")
    st.caption("Low ≤ 0.35; Medium > 0.35 to 0.65; High > 0.65. A score of 0.503 does not mean 50.3% of jobs will disappear.")
    values_table(bands.assign(Share=bands.Share.map('{:.1%}'.format)), "Read risk-band counts and shares")
    counts = full.Hiring_Trend_2026.value_counts().reindex(HIRING_ORDER, fill_value=0).rename_axis("Hiring label").reset_index(name="Profiles")
    counts["Share"] = counts.Profiles / len(full)
    fig = px.bar(counts, x="Hiring label", y="Share", color="Hiring label", text="Profiles", color_discrete_map=HIRING_COLORS)
    chart(fig.update_layout(showlegend=False).update_yaxes(tickformat=".0%", range=[0, 1], title="Share of profiles"), 300)
    st.write("Growing and Stable each label 1,010 profiles; Declining labels 980. This near balance sets a roughly one-third accuracy baseline.")
    values_table(counts.assign(Share=counts.Share.map('{:.1%}'.format)), "Read hiring-label counts and shares")
    st.info("Explore profiles for comparisons, Skills & upskilling for requirements, or Test the evidence for statistics and models.")

def show_explorer(frame, full):
    population_cards(frame)
    view = st.segmented_control("Explore", ["Group comparisons", "Relationships", "Salary distributions"], default="Group comparisons", key="explore_view")
    if view == "Group comparisons":
        dimension = st.selectbox("Compare by", ["Job_Title", "Industry", "Country"], format_func=lambda x: LABELS[x], key="dimension")
        groups = summarize_groups(frame, dimension)
        small = groups.Profiles.lt(30)
        if small.any():
            st.warning(f"{small.sum()} of {len(groups)} groups have fewer than 30 profiles. Means can be unstable. Counts and spread appear below; 30 is a display caution, not a reliability guarantee.")
        if st.checkbox("Hide groups with fewer than 30 profiles", key="hide_small"):
            groups = groups.loc[~small].copy()
        order = st.selectbox("Group order", ["Alphabetical", "Mean score (descriptive order)"], key="group_order")
        groups = groups.sort_values(dimension if order == "Alphabetical" else "Risk", ascending=order == "Alphabetical").copy()
        if groups.empty:
            st.info("No groups remain after hiding small groups. Uncheck the option or broaden the filters.")
            return
        groups["Label"] = groups.apply(lambda r: f"{r[dimension]} · n={r.Profiles}" + (" · small" if r.Profiles < 30 else ""), axis=1)
        st.subheader("Compare means alongside the spread of individual scores")
        fig = go.Figure(); xs, ys = [], []
        for _, row in groups.iterrows():
            xs.extend([row.Risk_Q1, row.Risk_Q3, None]); ys.extend([row.Label, row.Label, None])
        fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", line=dict(color="#CCC6E5", width=7), name="Middle 50% of scores", hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=groups.Risk, y=groups.Label, mode="markers", name="Mean score",
            marker=dict(size=10, color=PURPLE, symbol=["diamond-open" if n < 30 else "circle" for n in groups.Profiles]),
            hovertemplate="%{y}<br>Mean %{x:.3f}<extra></extra>"))
        fig.add_vline(x=full.AI_Replacement_Risk.mean(), line_dash="dot", line_color=TEAL, annotation_text="Full-file mean", annotation_position="top")
        fig.update_xaxes(range=[0, 1], title="Supplied risk score (0–1)")
        fig.update_yaxes(categoryorder="array", categoryarray=groups.Label.tolist()[::-1])
        chart(fig, max(350, len(groups) * 29 + 110))
        st.caption("Pale lines: middle 50% of profile scores, not confidence intervals. Open diamonds: small groups. Unknown sampling prevents population-valid uncertainty claims.")
        st.write(f"The {len(groups)} displayed means span {groups.Risk.min():.3f}–{groups.Risk.max():.3f}. These are sample summaries, not a ranking of safer careers.")
        values_table(groups[[dimension, "Profiles", "Risk", "Risk_Q1", "Risk_Q3", "Median_salary"]].rename(columns={dimension: LABELS[dimension], "Risk": "Mean score", "Risk_Q1": "25th percentile", "Risk_Q3": "75th percentile", "Median_salary": "Median salary (USD)"}), "Read group sizes, means, and spread")
        with st.expander("Compare two occupation distributions"):
            occupations = sorted(frame.Job_Title.unique())
            if len(occupations) < 2:
                st.info("Include at least two occupations to compare.")
            else:
                choices = st.multiselect("Occupations", occupations, default=occupations[:2], max_selections=2)
                subset = frame.loc[frame.Job_Title.isin(choices)]
                if not subset.empty:
                    chart(px.box(subset, x="AI_Replacement_Risk", y="Job_Title", orientation="h", points=False, labels=LABELS).update_xaxes(range=[0, 1]), 300)
                    st.caption("Compare spread as well as means; inspect the group counts above.")
    elif view == "Relationships":
        field = st.selectbox("Compare risk with", ["Average_Salary_USD", "Job_Growth_2030", "Future_Demand_Score"], format_func=lambda x: LABELS[x], key="relationship")
        st.subheader("Inspect individual profiles behind the averages")
        if len(frame) > 1 and frame[field].nunique() > 1 and frame.AI_Replacement_Risk.nunique() > 1:
            st.write(f"Selected profiles: n = {len(frame):,}; Pearson r = {frame[field].corr(frame.AI_Replacement_Risk):.3f}. This measures linear association, not causation or every possible relationship.")
        else:
            st.info("Correlation is undefined for a single profile or a constant value.")
        fig = px.scatter(frame, x=field, y="AI_Replacement_Risk", opacity=.35, hover_data=["Job_Title", "Industry"], labels=LABELS)
        fig.update_traces(marker=dict(size=5)); fig.update_yaxes(range=[0, 1])
        if field == "Future_Demand_Score":
            fig.update_xaxes(range=[0, 1])
        elif field == "Job_Growth_2030":
            fig.update_xaxes(range=[-10, 45], ticksuffix="%"); fig.add_vline(x=0, line_dash="dot", line_color=GRAY)
        chart(fig, 420)
        st.caption("Demand and 2030 growth are supplied estimates with undocumented methods. Mean profile growth is not aggregate employment growth. Salary price year is unknown.")
        values_table(frame.groupby("Job_Title").agg(Profiles=("Employee_ID", "size"), Mean_risk=("AI_Replacement_Risk", "mean"), Mean_comparison=(field, "mean")).rename(columns={"Mean_risk": "Mean risk score", "Mean_comparison": f"Mean {LABELS[field]}"}), "Read descriptive values by occupation")
    else:
        dimension = st.selectbox("Salary distribution by", ["Education_Level", "Risk_Group", "Job_Title"], format_func=lambda x: LABELS[x])
        counts = frame.groupby(dimension).size()
        if counts.lt(30).any():
            st.warning("Some salary groups have fewer than 30 profiles; inspect their counts cautiously.")
        st.subheader("Compare salary distributions, not just typical values")
        chart(px.box(frame, x="Average_Salary_USD", y=dimension, orientation="h", points=False, labels=LABELS,
            category_orders={"Education_Level": EDUCATION_ORDER, "Risk_Group": RISK_ORDER}), max(340, len(counts) * 29 + 100))
        summary = frame.groupby(dimension).Average_Salary_USD.agg(Profiles="size", Median="median", Q1=lambda x: x.quantile(.25), Q3=lambda x: x.quantile(.75))
        st.caption("This describes supplied salary fields, not education's effect on actual pay. The salary-estimation method and price year are unknown.")
        values_table(summary, "Read salary quartiles and sample sizes")

def show_skills(frame):
    skills = skill_summary(frame)
    cards([("Upskilling indicated", f"{frame.Upskilling_Needed.eq('Yes').mean():.1%}", f"{frame.Upskilling_Needed.eq('Yes').sum():,} of {len(frame):,} selected profiles."),
        ("Listed skills per profile", f"{frame.Skill_Count.mean():.1f}", "Requirements listed; not a proficiency score.")])
    st.subheader("Compare the frequency of listed requirements")
    st.write(f"Across selected profiles, skill shares range from {skills.Share.min():.1%} to {skills.Share.max():.1%}. Frequency does not establish a shortage, future demand, or protection from AI replacement.")
    count = st.slider("Skills to display", 5, 18, 12)
    fig = px.bar(skills.head(count), x="Share", y="Skill", orientation="h", text="Profiles", hover_data={"Share": ":.1%"}, labels={"Share": "Share of selected profiles"})
    chart(fig.update_yaxes(categoryorder="total ascending").update_xaxes(range=[0, 1], tickformat=".0%"), max(360, count * 29 + 90))
    st.caption("Labels are profile counts. Profiles may list multiple skills, so shares do not sum to 100%.")
    values_table(skills.assign(Share=skills.Share.map('{:.1%}'.format), Upskilling_share=skills.Upskilling_share.map('{:.1%}'.format)).rename(columns={"Mean_risk": "Mean supplied risk", "Upskilling_share": "Upskilling share"}), "Read all skill counts and shares")
    selected = st.selectbox("Inspect one skill", sorted(skills.Skill.tolist()), key="selected_skill")
    row = skills.set_index("Skill").loc[selected]
    st.info(f"{selected}: {int(row.Profiles):,} profiles ({row.Share:.1%}); mean supplied risk {row.Mean_risk:.3f}; upskilling flag {row.Upskilling_share:.1%}. Descriptive associations only.")
    if row.Profiles < 30:
        st.warning("This skill summary is based on fewer than 30 profiles.")
    st.subheader("Upskilling flags by automation level")
    up = upskilling_by_automation(frame)
    up["Label"] = up.Automation_Level + " · n=" + up.Profiles.astype(str)
    fig = px.bar(up, x="Label", y="Share", text=up.Share.map('{:.1%}'.format), labels={"Label": "Automation level and group size", "Share": "Share flagged for upskilling"})
    chart(fig.update_yaxes(range=[0, 1], tickformat=".0%"), 330)
    st.write(f"Observed shares range from {up.Share.min():.1%} to {up.Share.max():.1%} across represented automation levels. The flag-assignment method is unknown.")
    if up.Profiles.lt(30).any():
        st.warning("Some automation groups have fewer than 30 profiles. Empty groups are omitted, not shown as 0%.")
    values_table(up[["Automation_Level", "Profiles", "Share"]].assign(Share=up.Share.map('{:.1%}'.format)), "Read automation counts and upskilling shares")

def show_statistics(full):
    st.subheader("Hiring labels look similar across automation levels")
    data = automation_hiring(full)
    data["Label"] = data.Automation_Level + " · n=" + data['Group N'].astype(str)
    fig = px.bar(data, x="Label", y="Share", color="Hiring label", barmode="stack", color_discrete_map=HIRING_COLORS,
        text=data.Share.map('{:.1%}'.format), hover_data={"Profiles": True, "Group N": True, "Share": ":.1%"},
        labels={"Label": "Automation level and group size", "Share": "Share within automation level"})
    chart(fig.update_yaxes(range=[0, 1], tickformat=".0%"), 360)
    st.write("The association is small: Cramér’s V = 0.019; chi-square p = 0.714 under its assumptions. This does not establish that automation has no effect on real hiring.")
    values_table(data[["Automation_Level", "Hiring label", "Profiles", "Group N", "Share"]].assign(Share=data.Share.map('{:.1%}'.format)), "Read automation and hiring composition")
    st.subheader("Numeric fields show weak linear relationships")
    st.write("All 28 numeric pairs have |r| below 0.055 in this file. That does not rule out all nonlinear relationships.")
    with st.expander("Inspect the correlation matrix"):
        corr = full[NUMERIC_COLUMNS].corr()
        corr.columns = [x.replace('_', ' ') for x in corr.columns]; corr.index = corr.columns
        chart(px.imshow(corr, text_auto=".2f", zmin=-1, zmax=1, color_continuous_scale="RdBu_r", aspect="auto"), 620)
        st.table(corr.round(3))
    st.subheader("Occupation accounts for a small share of variation")
    st.write("Occupation grouping accounts for 1.15% of observed risk-score variation (eta squared). Unadjusted ANOVA p = 0.016 does not establish occupation-pair differences or causal effects.")
    st.warning("Exploratory diagnostics of this file: sampling, independence, and data generation are unverified. Inference to real workers or labor markets is unsupported.")
    adjusted = st.checkbox("Show multiple-testing sensitivity analysis", key="adjust_p")
    table = evidence(); columns = ["Question", "Test", "Effect size", "Effect measure", "p-value"]
    if adjusted:
        columns += ["Bonferroni p (six tests)", "Holm p (six tests)"]
        st.info("Treating six EDA tests as one family gives adjusted occupation p = 0.098; none is below 0.05. With only the three ANOVAs as a family, that result narrowly survives Bonferroni adjustment. This is a sensitivity analysis; no family was pre-specified.")
    st.dataframe(table[columns].style.format({c: "{:.4f}" for c in columns if c not in ["Question", "Test", "Effect measure"]}), hide_index=True, width="stretch")
    st.caption("Effect sizes have different definitions across rows. P-values are unadjusted unless explicitly labeled otherwise. Nonsignificance does not prove absence of an effect.")

def show_regression():
    reg = load_table("model_results_regression.csv")
    st.subheader("Training fit did not transfer to unseen profiles")
    cards([("Random Forest training R²", "0.612", "Fit on 2,400 training profiles."), ("Random Forest test R²", "−0.003", "Around a constant-mean reference on 600 test profiles.")])
    metric = st.selectbox("Evaluation metric", ["Test R²", "MAE", "RMSE"], key="reg_metric")
    fig = px.scatter(reg, x=metric, y="Model", text=metric, labels={metric: metric + (" · higher is better" if metric == "Test R²" else " · lower is better")})
    fig.update_traces(marker=dict(size=11), textposition="top center", texttemplate="%{x:.3f}")
    fig.add_vline(x=float(reg.iloc[0][metric]), line_dash="dot", line_color=TEAL, annotation_text="Mean baseline")
    chart(fig.update_xaxes(range=[-.1, .1] if metric == "Test R²" else [0, .3]), 330)
    st.write("None of the tested models improves reported test R² over the mean baseline. Linear Regression has slightly lower reported MAE (0.224 vs 0.226); that small difference alone does not establish useful predictive performance.")
    with st.expander("Compare training and test R²"):
        fig = go.Figure()
        for _, r in reg.iterrows():
            fig.add_trace(go.Scatter(x=[r['Train R²'], r['Test R²']], y=[r.Model, r.Model], mode="lines+markers", showlegend=False,
                marker=dict(size=10, color=[PURPLE, TEAL]), line=dict(color="#CCC6E5"), text=["Training", "Test"], hovertemplate="%{text}: %{x:.3f}<extra></extra>"))
        chart(fig.update_xaxes(range=[-.1, 1], title="R² · purple training / teal test"), 330)
        st.caption("The RF gap is consistent with overfitting. This evaluates specific pipelines, not every possible model.")
    values_table(reg, "Read all regression metrics")
    st.caption("R² zero uses the test-target mean; the trained mean baseline uses the training mean, so values can differ slightly. MAE/RMSE use 0–1 score units. Exports are rounded to three decimals.")

def show_classification():
    clf = load_table("model_results_classification.csv")
    st.subheader("The hiring classifier does not beat baseline accuracy")
    st.write("RF: 195/600 correct (32.5%), versus approximately 202/600 (33.7%) for the majority-class baseline.")
    metric = st.selectbox("Classification metric", ["Accuracy", "Macro F1"], key="clf_metric")
    fig = px.bar(clf, x=metric, y="Model", orientation="h", text=metric)
    fig.update_traces(texttemplate="%{x:.1%}" if metric == "Accuracy" else "%{x:.3f}", textposition="outside")
    fig.update_xaxes(range=[0, 1], tickformat=".0%" if metric == "Accuracy" else ".1f")
    fig.add_vline(x=float(clf.iloc[0][metric]), line_dash="dot", line_color=TEAL, annotation_text="Majority baseline")
    chart(fig, 330)
    st.write("Macro F1 weights each class equally. Learned models cover more classes than the constant baseline, improving macro F1 while accuracy remains weak.")
    with st.expander("Inspect the confusion matrix"):
        cm = pd.DataFrame([[77, 68, 57], [74, 69, 59], [77, 70, 49]], index=HIRING_ORDER, columns=HIRING_ORDER)
        mode = st.radio("Confusion matrix units", ["Counts", "Within-actual-class share"], horizontal=True, key="cm_mode")
        display = cm if mode == "Counts" else cm.div(cm.sum(axis=1), axis=0)
        chart(px.imshow(display, text_auto=True if mode == "Counts" else ".1%", zmin=0, zmax=None if mode == "Counts" else 1,
            color_continuous_scale="Purples", labels={"x": "Predicted label", "y": "Actual label", "color": mode}), 420)
        st.write("Recall: Growing 38.1%, Stable 34.2%, Declining 25.0%. The model distinguishes labels poorly.")
        st.table(display)
        st.caption("Transcribed from the team's test-set figure. Row supports: 202, 202, 196; diagonal sum: 195.")
    values_table(clf, "Read classification metrics and cross-validation")
    st.caption("One-sided binomial test against uniform chance (1/3): p = 0.682. This is not a paired comparison with the majority classifier. No fitted classifier was exported.")

def show_importance():
    st.subheader("Shuffling some inputs improves this weak model's score")
    target = st.selectbox("Prediction task", ["Hiring classification", "Risk regression"], key="importance_target")
    classification = target == "Hiring classification"
    source = load_table("feature_importance_classification.csv" if classification else "feature_importance_regression.csv")
    direction = st.selectbox("Features to display", ["All 36 features", "Positive importance", "Negative importance"], key="importance_direction")
    imp = source.copy()
    if direction == "Positive importance":
        imp = imp.loc[imp.Importance.gt(0)]
    elif direction == "Negative importance":
        imp = imp.loc[imp.Importance.lt(0)]
    imp = imp.sort_values("Importance"); factor = 100 if classification else 1
    fig = go.Figure(go.Scatter(x=imp.Importance * factor, y=imp.Feature.str.replace('_', ' '), mode="markers",
        marker=dict(size=8, color=PURPLE), error_x=dict(type="data", array=imp.Std * factor)))
    bound = float(((source.Importance.abs() + source.Std) * factor).max()) * 1.1
    fig.add_vline(x=0, line_color=GRAY)
    chart(fig.update_xaxes(range=[-bound, bound], title="Accuracy change (percentage points)" if classification else "Change in R²"), max(400, len(imp) * 26 + 130))
    st.write("Importance = original score minus score after shuffling. Negative values mean shuffling improved the measured score; they do not mean a feature protects jobs.")
    if classification:
        st.info(f"{source.Importance.lt(-.01).sum()} of 36 features have mean importance below −1 accuracy percentage point. Years Experience is most negative (−1.733 points). Both signs are shown.")
    st.caption("Test set; 10 permutations, seed 42. Error bars: shuffle SD, not confidence intervals or significance tests. This diagnoses a weak model; it does not establish causal drivers.")
    values_table(source, "Read all 36 importances in original score units")

def show_clusters():
    st.subheader("Four descriptive partitions, with limited separation")
    profiles = load_table("cluster_profiles.csv")
    profiles["Cluster"] = profiles.Cluster.replace({"At-risk, lower-paid": "Higher score / lower salary", "Safe, lower-paid": "Lower score / lower salary",
        "Well-paid, low demand": "Higher salary / lower demand", "Well-paid & in demand": "Higher salary / higher demand"})
    st.write("KMeans partitioned standardized risk, salary, and demand. Four clusters were chosen for interpretability; six gave the highest tested silhouette. Differences on the inputs used to create clusters are expected, not evidence of natural job types.")
    metrics = profiles.set_index("Cluster")[["Avg_AI_Risk", "Avg_Salary", "Avg_Future_Demand"]]
    standardized = (metrics - metrics.mean()) / metrics.std(ddof=0)
    standardized.columns = ["Mean risk", "Mean salary", "Mean demand"]
    chart(px.imshow(standardized, text_auto=".1f", color_continuous_scale="RdBu_r", color_continuous_midpoint=0, aspect="auto", labels={"color": "Standardized mean"}), 380)
    st.caption("For display, each feature is standardized across the four exported cluster means; this is not the original fitted KMeans scaler. Raw values and sizes below.")
    st.table(profiles)
    chart(px.line(x=list(range(2, 9)), y=[.246, .242, .270, .271, .286, .283, .280], markers=True,
        labels={"x": "Number of clusters (k)", "y": "Silhouette score"}).update_yaxes(range=[0, 1]), 300)
    st.caption("Scores from modeling notebook cell 18. Row labels and fitted scaler/KMeans were not exported, so original cluster membership cannot be filtered.")

def show_evidence(full):
    task = st.selectbox("Evidence to inspect", ["Statistics", "Risk regression", "Hiring classification", "Feature importance", "Clustering (appendix)"], key="evidence_task")
    if task == "Statistics":
        show_statistics(full)
    else:
        {"Risk regression": show_regression, "Hiring classification": show_classification, "Feature importance": show_importance, "Clustering (appendix)": show_clusters}[task]()
        with st.expander("How the models were evaluated"):
            st.write("80/20 holdout: 2,400 training / 600 test profiles, seed 42; stratified for classification. Separate five-fold CV uses all 3,000 rows with shuffled KFold / StratifiedKFold, seed 42. Preprocessing is fitted inside each pipeline/fold.")
            st.write("Holdout and full-data CV overlap in rows; they are not independent experiments. No external validation, fold-level variability, or hyperparameter search was supplied. Metrics come from team exports, without retraining.")

def show_methods(frame, full):
    st.subheader("Where every number comes from")
    st.write("Original CSV → team cleaning → clean_data.csv → dashboard summaries. Separately, modeling exports evaluation tables and figures. The dashboard does not use the saved model to assign risk scores.")
    st.table(pd.DataFrame([
        ["Risk, demand, salary, growth, hiring labels", "Already supplied in original CSV", "Original estimation/collection methods unknown"],
        ["Bands, quartiles, skill flags", "Cleaning notebook, cell 15", "Derived definitions; not extra observations"],
        ["Counts, means, shares, correlations, six tests", "Computed from clean_data.csv", "Equal profile weights; scope labeled"],
        ["Model metrics and importance", "Modeling notebook / exported CSVs", "Original evaluation; rounded metrics; no retraining"],
    ], columns=["Information", "Source", "Interpretation"]))
    with st.expander("Definitions, cleaning checks, and data dictionary"):
        st.write("3,000 rows retained; 20 original columns expanded to 42. No missing cells, duplicate rows/IDs, or IQR outliers across eight original numeric fields. These checks do not establish authenticity or representativeness.")
        st.write("Risk: Low ≤0.35; Medium >0.35 to ≤0.65; High >0.65. Experience: 0–5, 6–15, 16–25. Salary bands use full-file quartiles, retained after filtering. Skill flags encode parsed requirements. The dictionary's approximate boundaries are superseded by these exact cleaning-code definitions.")
        st.dataframe(load_table("data_dictionary.csv"), hide_index=True, width="stretch")
    with st.expander("Model inputs, parameters, and export limitations"):
        st.write("Both tasks use 36 inputs. Ordered education/automation/AI use; one-hot nominal fields; standardized numeric fields. Regression includes hiring label; classification includes supplied risk. Those indicators must be known at prediction time. IDs are excluded; skill text uses 18 flags plus count. Risk_Group is omitted to avoid regression-target leakage; experience/salary groups duplicate numeric fields.")
        st.table(pd.DataFrame([["RF regression", "200 trees; leaf minimum 5; seed 42"], ["RF classification", "300 trees; leaf minimum 5; seed 42"],
            ["Logistic Regression", "max_iter=1000"], ["Cross-validation", "5 shuffled folds; seed 42; full file"]], columns=["Procedure", "Parameters"]))
        st.write("The saved regression pipeline was refitted on all rows and records scikit-learn 1.9.1. Independent median defaults set all skill flags to zero but Skill_Count to four—an inconsistent profile. It is not loaded here. No fitted classifier or clustering pipeline was exported.")
    with st.expander("Other profile composition (optional context)"):
        field = st.selectbox("Profile attribute", ["AI_Tool_Usage", "Remote_Work_Possibility", "Company_Size", "Work_Hours_Per_Week", "Performance_Score", "Job_Satisfaction", "Years_Experience"], format_func=lambda x: x.replace('_', ' '))
        if pd.api.types.is_numeric_dtype(full[field]):
            chart(px.histogram(full, x=field, nbins=25, labels={field: field.replace('_', ' ')}).update_yaxes(title="Profiles"), 300)
        else:
            counts = full[field].value_counts().rename_axis(field).reset_index(name="Profiles")
            chart(px.bar(counts, x=field, y="Profiles", category_orders={"AI_Tool_Usage": ["Low", "Moderate", "High"]}, labels={field: field.replace('_', ' ')}), 300)
        st.caption("Full-file composition. Balanced categories and flat distributions suggest possible synthetic data, but do not prove it.")
    st.subheader("Browse the selected profiles")
    scope(f"Table/download: {len(frame):,} selected profiles. Methods above stay fixed.")
    search = st.text_input("Search occupation, industry, country, or skills", placeholder="For example: Python or Healthcare", key="data_search")
    display = frame
    if search:
        display = frame.loc[frame[["Job_Title", "Industry", "Country", "Required_Skills"]].apply(lambda col: col.str.contains(search, case=False, regex=False)).any(axis=1)]
    columns = st.multiselect("Columns to show and download", full.columns.tolist(), default=["Job_Title", "Industry", "Country", "AI_Replacement_Risk", "Average_Salary_USD", "Required_Skills"], key="data_columns")
    st.caption(f"{len(display):,} matching profiles · {len(columns)} columns · download matches search and column selection.")
    st.dataframe(display[columns], hide_index=True, width="stretch")
    if columns:
        st.download_button("Download displayed profiles · CSV", display[columns].to_csv(index=False).encode('utf-8'), "ai_jobs_selected_profiles.csv", "text/csv", key="download_profiles")
    else:
        st.info("Choose at least one column to enable the profile download.")
    st.download_button("Download full-file statistical diagnostics · CSV", evidence().to_csv(index=False).encode('utf-8'), "ai_jobs_statistical_evidence.csv", "text/csv", key="download_statistics")
    st.caption("Statistical download always covers the full file, with labeled six-test adjustments; profile filters and search do not apply.")

try:
    full = load_data()
except (OSError, ValueError) as exc:
    st.error(f"Could not load dashboard data: {exc}")
    st.stop()
st.markdown('''<div class="hero"><div class="eyebrow">MASTER'S DATA SCIENCE · AI IMPACT ON JOBS</div><h1>Exploring an AI jobs dataset</h1><p>Risk, demand, skills—and the limits of prediction.</p></div>''', unsafe_allow_html=True)
st.markdown('<div class="source-note"><b>Source context:</b> 3,000 supplied profiles · 20 occupations · 10 countries. Risk scores are already in the source CSV; their original estimation method is undocumented. Scores and projections are not observed job losses or validated personal probabilities.</div>', unsafe_allow_html=True)
page = st.radio("Dashboard section", PAGES, horizontal=True, label_visibility="collapsed", key="navigation_v2")
filterable = page in ("Explore profiles", "Skills & upskilling", "Methods & data")
if "saved_filters" not in st.session_state:
    st.session_state.saved_filters = {column: [] for column in FILTER_COLUMNS}

def save_filter(column):
    st.session_state.saved_filters[column] = st.session_state[f"selection_{column}"]

def reset_filters():
    for column in FILTER_COLUMNS:
        st.session_state[f"selection_{column}"] = []
        st.session_state.saved_filters[column] = []

with st.sidebar:
    st.markdown("### ◈ WORK / 2030")
    st.caption("AN ACADEMIC DATA EXPLORATION")
    if filterable:
        st.markdown("#### Profile filters")
        st.caption("Leave blank to include all values. Filters combine across fields.")
        st.button("Reset filters", on_click=reset_filters, width="stretch", key="reset")
        selections = {}
        for column in FILTER_COLUMNS:
            if f"selection_{column}" not in st.session_state:
                st.session_state[f"selection_{column}"] = st.session_state.saved_filters[column]
        for column in ["Country", "Industry"]:
            selections[column] = st.multiselect(LABELS[column], sorted(full[column].unique()), placeholder="All values", key=f"selection_{column}", on_change=save_filter, args=(column,))
        with st.expander("Occupation, education & risk band"):
            for column in ["Job_Title", "Education_Level", "Risk_Group"]:
                options = EDUCATION_ORDER if column == "Education_Level" else RISK_ORDER if column == "Risk_Group" else sorted(full[column].unique())
                selections[column] = st.multiselect(LABELS[column], options, placeholder="All values", key=f"selection_{column}", on_change=save_filter, args=(column,))
        frame = filter_data(full, resolve_filter_selections(full, selections))
        st.write(f"**{len(frame):,} / {len(full):,} profiles**")
        if not any(selections.values()):
            st.caption("All profiles · no filters active")
        if selections['Risk_Group']:
            st.warning("Risk-band filtering restricts the score being compared; it changes the distribution by construction.")
    else:
        frame = full
        st.info("Full dataset / original evaluation. Profile filters are available in Explore profiles, Skills & upskilling, and the data browser.")
    st.divider()
    st.caption("2026 hiring labels and 2030 projections are separate attributes, not a historical time series.")
    st.caption("Source URL and generation method were not supplied. Synthetic-looking distributions do not prove synthetic origin.")
if page == "Overview":
    scope("Full-file findings · 3,000 profiles · profile filters do not apply")
    show_overview(full)
elif page == "Test the evidence":
    scope("Fixed evidence · full-file statistics and original model evaluations · profile filters do not apply")
    show_evidence(full)
elif page == "Methods & data":
    show_methods(frame, full)
else:
    scope(f"Selected profiles · {len(frame):,} of {len(full):,} ({len(frame)/len(full):.1%}) · summaries below follow filters")
    if frame.empty:
        st.info("No profiles match these combinations. Broaden a selection or use Reset filters.")
    else:
        if len(frame) < 30:
            st.warning("Fewer than 30 profiles selected; summaries may be unstable.")
        if selections['Risk_Group']:
            st.info("Risk-band selection truncates the score distribution; comparisons are conditional on those bands.")
        if page == "Explore profiles":
            show_explorer(frame, full)
        else:
            show_skills(frame)
st.divider()
st.caption("AI Impact on Jobs · Master's Data Science Engineering with Python · Supplied profiles and team outputs · Descriptive academic exploration")
