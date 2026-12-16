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
BLUE, TEAL, GRAY = "#1E3A8A", "#168A91", "#64748B"
HIRING_COLORS = {"Growing": TEAL, "Stable": BLUE, "Declining": "#7995B6"}
px.defaults.color_discrete_sequence = [BLUE, TEAL, "#93B5DE", "#607A9B"]
LABELS = {"Job_Title": "Occupation", "Industry": "Industry", "Country": "Country",
    "Education_Level": "Education", "AI_Replacement_Risk": "Supplied risk score (0–1)",
    "Future_Demand_Score": "Supplied demand score (0–1)", "Average_Salary_USD": "Annual salary field (USD)",
    "Job_Growth_2030": "Projected growth (%)", "Automation_Level": "Automation level", "Risk_Group": "Project risk band"}
PAGES = ["Overview", "Profiles", "Skills", "Evidence", "Methods & data"]
st.markdown("""<style>
.block-container{padding:3.4rem 1.35rem 1rem;max-width:1500px}
[data-testid="stVerticalBlock"]{gap:.65rem}
h1,h2,h3{letter-spacing:-.025em}
h3{font-size:1.1rem!important;padding:.2rem 0!important}
section[data-testid="stSidebar"]{border-right:1px solid #DFEAF4;background:#F1F5F9}
[data-testid="stSidebarUserContent"]{padding-top:1rem}
.topbar{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:3px 14px;background:#172E60;border:1px solid #172E60;border-radius:8px;padding:9px 14px;margin-bottom:3px}
.topbar h1{font-size:1.2rem;font-weight:700;color:#FFFFFF!important;margin:0;padding:0;line-height:1.4}
.topbar span{font-size:.88rem;color:#DCE7FC;line-height:1.4}
.source-note{font-size:.85rem;color:#526A81;line-height:1.45;margin:0}
.card-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,165px),1fr));gap:9px;margin:3px 0 7px}
.overview-grid{grid-template-columns:repeat(4,minmax(0,1fr))}
.card{background:white;border:1px solid #E2E8F0;border-top:3px solid #1E3A8A;border-radius:7px;padding:9px 12px;box-shadow:0 1px 2px #0F172A08;min-width:0}
.card .label{font-size:.85rem;color:#52677D;overflow-wrap:anywhere}
.card .value{font-size:1.4rem;font-weight:700;color:#172E60;margin:3px 0;line-height:1.2;overflow-wrap:anywhere}
.card .detail{font-size:.8rem;color:#65758B;line-height:1.35}
.scope{color:#526A81;margin:0 0 3px;font-size:.84rem;line-height:1.4}
[data-baseweb="tab-list"]{gap:0;border-bottom:1px solid #D7E5F2}
button[data-baseweb="tab"]{padding:8px 14px;min-height:38px;height:auto;border-radius:7px 7px 0 0;color:#526A81}
button[data-baseweb="tab"][aria-selected="true"]{background:#EAF4FF;color:#155FA8;font-weight:600}
[data-baseweb="tab-highlight"]{background:#1E3A8A;height:3px}
.st-key-navigation_v3 [role="tablist"]{gap:4px;border-bottom:1px solid #D2E6FA}
.st-key-navigation_v3 [role="tab"]{padding:8px 14px;min-height:38px;border:1px solid transparent;border-bottom:0;border-radius:7px 7px 0 0;color:#526A81}
.st-key-navigation_v3 [role="tab"][aria-selected="true"]{background:#EEF2FF;border-color:#CBD5E1;color:#1E3A8A;font-weight:600}
[data-testid="stTabContent"]{padding-top:10px}
div[data-testid="stPlotlyChart"]{background:white;border:1px solid #E2E8F0;border-radius:7px}
[data-testid="stVerticalBlockBorderWrapper"]{border-color:#E2E8F0!important;box-shadow:0 1px 3px #0F172A06}
.st-key-risk_panel [data-testid="stPlotlyChart"],.st-key-hiring_panel [data-testid="stPlotlyChart"]{border:0}
.st-key-risk_panel h3,.st-key-hiring_panel h3{color:#172E60}
[data-testid="stPopover"] button{font-size:.82rem}

[data-testid="stCaptionContainer"] p{font-size:.82rem;line-height:1.4}
@media(max-width:700px){.block-container{padding:3.4rem 1rem 1rem}.overview-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.card .value{font-size:1.25rem}.topbar{padding:8px 12px}button[data-baseweb="tab"]{padding:7px 10px}}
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

def cards(items, overview=False):
    content = []
    for label, value, detail in items:
        content.append(f'<div class="card"><div class="label">{html.escape(label)}</div><div class="value">{html.escape(value)}</div><div class="detail">{html.escape(detail)}</div></div>')
    st.markdown('<div class="card-grid' + (' overview-grid' if overview else '') + '">' + ''.join(content) + '</div>', unsafe_allow_html=True)

def scope(text):
    st.markdown(f'<div class="scope">{html.escape(text)}</div>', unsafe_allow_html=True)

def chart(fig, height=300):
    fig.update_layout(template="plotly_white", height=height, font=dict(family="Inter, sans-serif", size=12, color="#475569"),
        margin=dict(l=8, r=12, t=24, b=24), paper_bgcolor="white", plot_bgcolor="white",
        legend_title_text="", legend=dict(orientation="h", y=-.24, x=0), hoverlabel=dict(bgcolor="white"))
    fig.update_xaxes(gridcolor="#EEF0F6", automargin=True); fig.update_yaxes(gridcolor="#EEF0F6", automargin=True)
    st.plotly_chart(fig, width="stretch", config={"displaylogo": False})

def values_table(frame, label="Read chart values"):
    with st.expander(label):
        st.dataframe(frame, height=min(300, 38 + 35 * len(frame)), width="stretch")

def chart_page(frame, label, key, size=8):
    """Keep long categorical charts readable without a tall page."""
    if len(frame) <= size:
        return frame
    count = (len(frame) + size - 1) // size
    index = st.selectbox(label, range(count), key=key,
        format_func=lambda i: f"{i * size + 1}–{min((i + 1) * size, len(frame))} of {len(frame)}")
    return frame.iloc[index * size:(index + 1) * size]

def show_overview(full):
    stats = evidence().set_index("Question")
    corr = full[NUMERIC_COLUMNS].corr()
    largest = corr.where(~np.eye(len(corr), dtype=bool)).abs().max().max()
    cards([("Profiles", f"{len(full):,}", "20 occupations · 10 countries"),
        ("Mean risk score", f"{full.AI_Replacement_Risk.mean():.3f}", "Supplied score, on a 0–1 scale"),
        ("Median salary", f"${full.Average_Salary_USD.median():,.0f}", "Annual USD field"),
        ("Upskilling indicated", f"{full.Upskilling_Needed.eq('Yes').mean():.1%}", "Share of supplied profiles"),
        ("Occupation effect", f"{stats.loc['AI risk by job title', 'Effect size']:.2%}", "Share of risk-score variance"),
        ("Largest correlation |r|", f"{largest:.4f}", "Across 28 numeric-field pairs"),
        ("Risk model test R²", "−0.003", "Random Forest; near baseline"),
        ("Hiring accuracy", "32.5%", "Majority baseline: 33.7%")], overview=True)
    st.caption("In this file: small occupation differences, weak correlations, and model results near baseline.")
    bands = full.Risk_Group.value_counts().reindex(RISK_ORDER).rename_axis("Project band").reset_index(name="Profiles")
    bands["Share"] = bands.Profiles / len(full)
    counts = full.Hiring_Trend_2026.value_counts().reindex(HIRING_ORDER, fill_value=0).rename_axis("Hiring label").reset_index(name="Profiles")
    counts["Share"] = counts.Profiles / len(full)
    left, right = st.columns(2, gap="medium")
    with left, st.container(border=True, key="risk_panel"):
        st.subheader("Risk-score distribution")
        fig = px.histogram(full, x="AI_Replacement_Risk", nbins=25, labels={"AI_Replacement_Risk": "Supplied risk score (0–1)"})
        for edge in [.35, .65]:
            fig.add_vline(x=edge, line_dash="dot", line_color=GRAY)
        chart(fig.update_xaxes(range=[0, 1]).update_yaxes(title="Profiles"), 200)
        st.caption("About one-third in each project band: Low ≤0.35; Medium ≤0.65; High >0.65.")
        values_table(bands.assign(Share=bands.Share.map('{:.1%}'.format)), "Band counts")
    with right, st.container(border=True, key="hiring_panel"):
        st.subheader("Hiring-label balance")
        fig = px.bar(counts, x="Hiring label", y="Share", color="Hiring label", text="Profiles", color_discrete_map=HIRING_COLORS)
        chart(fig.update_layout(showlegend=False).update_yaxes(tickformat=".0%", range=[0, 1], title="Profile share"), 200)
        st.caption("Growing / Stable: 1,010 each. Declining: 980. Labels are nearly balanced.")
        values_table(counts.assign(Share=counts.Share.map('{:.1%}'.format)), "Hiring counts")

def show_explorer(frame, full):
    st.caption(f"Mean supplied risk {frame.AI_Replacement_Risk.mean():.3f} · Median annual salary ${frame.Average_Salary_USD.median():,.0f} · Salary source year unknown.")
    view = st.segmented_control("Explore", ["Group comparisons", "Relationships", "Salary distributions"], default="Group comparisons", key="explore_view")
    if view == "Group comparisons":
        compare, ordering, paging = st.columns(3)
        with compare:
            dimension = st.selectbox("Compare by", ["Job_Title", "Industry", "Country"], format_func=lambda x: LABELS[x], key="dimension")
        groups = summarize_groups(frame, dimension)
        small = groups.Profiles.lt(30)
        if small.any():
            st.warning(f"{small.sum()} of {len(groups)} groups have fewer than 30 profiles; means may be unstable. This is a display caution, not a reliability guarantee.")
        if st.checkbox("Hide groups with fewer than 30 profiles", key="hide_small"):
            groups = groups.loc[~small].copy()
        with ordering:
            order = st.selectbox("Group order", ["Alphabetical", "Mean score (descriptive order)"], key="group_order")
        groups = groups.sort_values(dimension if order == "Alphabetical" else "Risk", ascending=order == "Alphabetical").copy()
        if groups.empty:
            st.info("No groups remain after hiding small groups. Uncheck the option or broaden the filters.")
            return
        all_groups = groups.copy()
        with paging:
            groups = chart_page(groups, "Groups on chart", "group_page")
        groups["Label"] = groups.apply(lambda r: f"{r[dimension]} · n={r.Profiles}" + (" · small" if r.Profiles < 30 else ""), axis=1)
        st.subheader("Group means & score spread")
        fig = go.Figure(); xs, ys = [], []
        for _, row in groups.iterrows():
            xs.extend([row.Risk_Q1, row.Risk_Q3, None]); ys.extend([row.Label, row.Label, None])
        fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", line=dict(color="#C6DEF3", width=7), name="Middle 50% of scores", hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=groups.Risk, y=groups.Label, mode="markers", name="Mean score",
            marker=dict(size=10, color=BLUE, symbol=["diamond-open" if n < 30 else "circle" for n in groups.Profiles]),
            hovertemplate="%{y}<br>Mean %{x:.3f}<extra></extra>"))
        fig.add_vline(x=full.AI_Replacement_Risk.mean(), line_dash="dot", line_color=TEAL, annotation_text="Full-file mean", annotation_position="top")
        fig.update_xaxes(range=[0, 1], title="Supplied risk score (0–1)")
        fig.update_yaxes(categoryorder="array", categoryarray=groups.Label.tolist()[::-1])
        chart(fig, 300)
        st.caption(f"Showing {len(groups)} of {len(all_groups)} groups. Lines: middle 50%, not confidence intervals. Open diamonds: n<30. Sample summaries, not career-safety rankings.")
        values_table(all_groups[[dimension, "Profiles", "Risk", "Risk_Q1", "Risk_Q3", "Median_salary"]].rename(columns={dimension: LABELS[dimension], "Risk": "Mean score", "Risk_Q1": "25th percentile", "Risk_Q3": "75th percentile", "Median_salary": "Median salary (USD)"}), "All group values")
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
        st.subheader("Individual profile relationships")
        if len(frame) > 1 and frame[field].nunique() > 1 and frame.AI_Replacement_Risk.nunique() > 1:
            st.caption(f"n = {len(frame):,} · Pearson r = {frame[field].corr(frame.AI_Replacement_Risk):.3f} · Linear association, not causation.")
        else:
            st.info("Correlation is undefined for a single profile or a constant value.")
        fig = px.scatter(frame, x=field, y="AI_Replacement_Risk", opacity=.35, hover_data=["Job_Title", "Industry"], labels=LABELS)
        fig.update_traces(marker=dict(size=5)); fig.update_yaxes(range=[0, 1])
        if field == "Future_Demand_Score":
            fig.update_xaxes(range=[0, 1])
        elif field == "Job_Growth_2030":
            fig.update_xaxes(range=[-10, 45], ticksuffix="%"); fig.add_vline(x=0, line_dash="dot", line_color=GRAY)
        chart(fig, 300)
        st.caption("Demand and 2030 growth are supplied estimates with undocumented methods. Mean profile growth is not aggregate employment growth. Salary price year is unknown.")
        values_table(frame.groupby("Job_Title").agg(Profiles=("Employee_ID", "size"), Mean_risk=("AI_Replacement_Risk", "mean"), Mean_comparison=(field, "mean")).rename(columns={"Mean_risk": "Mean risk score", "Mean_comparison": f"Mean {LABELS[field]}"}), "Read descriptive values by occupation")
    else:
        dimension = st.selectbox("Salary distribution by", ["Education_Level", "Risk_Group", "Job_Title"], format_func=lambda x: LABELS[x])
        counts = frame.groupby(dimension).size()
        if counts.lt(30).any():
            st.warning("Some salary groups have fewer than 30 profiles; inspect their counts cautiously.")
        group_names = pd.DataFrame({dimension: sorted(frame[dimension].unique())})
        shown = chart_page(group_names, "Groups on chart", "salary_page")[dimension]
        st.subheader("Salary distributions")
        chart(px.box(frame.loc[frame[dimension].isin(shown)], x="Average_Salary_USD", y=dimension, orientation="h", points=False, labels=LABELS,
            category_orders={"Education_Level": EDUCATION_ORDER, "Risk_Group": RISK_ORDER}), 300)
        summary = frame.groupby(dimension).Average_Salary_USD.agg(Profiles="size", Median="median", Q1=lambda x: x.quantile(.25), Q3=lambda x: x.quantile(.75))
        st.caption("This describes supplied salary fields, not education's effect on actual pay. The salary-estimation method and price year are unknown.")
        values_table(summary, "Read salary quartiles and sample sizes")

def show_skills(frame):
    skills = skill_summary(frame)
    cards([("Upskilling indicated", f"{frame.Upskilling_Needed.eq('Yes').mean():.1%}", f"{frame.Upskilling_Needed.eq('Yes').sum():,} of {len(frame):,} selected profiles."),
        ("Listed skills per profile", f"{frame.Skill_Count.mean():.1f}", "Requirements listed; not a proficiency score.")])
    view = st.segmented_control("Skills view", ["Skill frequency", "Upskilling flags"], default="Skill frequency", key="skills_view")
    if view == "Skill frequency":
        left, right = st.columns(2)
        with left:
            count = st.slider("Skills to display", 5, 18, 8)
        with right:
            selected = st.selectbox("Inspect one skill", sorted(skills.Skill.tolist()), key="selected_skill")
        fig = px.bar(skills.head(count), x="Share", y="Skill", orientation="h", text="Profiles", hover_data={"Share": ":.1%"}, labels={"Share": "Share of selected profiles"})
        chart(fig.update_yaxes(categoryorder="total ascending").update_xaxes(range=[0, 1], tickformat=".0%"), min(360, count * 22 + 80))
        row = skills.set_index("Skill").loc[selected]
        st.caption(f"{selected}: n={int(row.Profiles):,} ({row.Share:.1%}) · Mean risk {row.Mean_risk:.3f} · Upskilling {row.Upskilling_share:.1%}.")
        st.caption("Overlapping requirements, not proficiency or proven protection from AI. Shares do not sum to 100%.")
        if row.Profiles < 30:
            st.warning("This skill summary has fewer than 30 profiles.")
        values_table(skills.assign(Share=skills.Share.map('{:.1%}'.format), Upskilling_share=skills.Upskilling_share.map('{:.1%}'.format)).rename(columns={"Mean_risk": "Mean supplied risk", "Upskilling_share": "Upskilling share"}), "All skill values")
    else:
        up = upskilling_by_automation(frame)
        up["Label"] = up.Automation_Level + " · n=" + up.Profiles.astype(str)
        fig = px.bar(up, x="Label", y="Share", text=up.Share.map('{:.1%}'.format), labels={"Label": "Automation level and group size", "Share": "Share flagged for upskilling"})
        chart(fig.update_yaxes(range=[0, 1], tickformat=".0%"), 280)
        st.caption(f"Shares range from {up.Share.min():.1%} to {up.Share.max():.1%}. Flag-assignment method unknown; descriptive associations only.")
        if up.Profiles.lt(30).any():
            st.warning("Some groups have n<30. Empty groups are omitted, not shown as 0%.")
        values_table(up[["Automation_Level", "Profiles", "Share"]].assign(Share=up.Share.map('{:.1%}'.format)), "Automation & upskilling values")

def show_statistics(full):
    view = st.segmented_control("Statistical view", ["Hiring & automation", "Correlations", "Statistical tests"], default="Hiring & automation", key="statistics_view")
    if view == "Hiring & automation":
        st.subheader("Hiring labels look similar across automation levels")
        data = automation_hiring(full)
        data["Label"] = data.Automation_Level + " · n=" + data['Group N'].astype(str)
        fig = px.bar(data, x="Label", y="Share", color="Hiring label", barmode="stack", color_discrete_map=HIRING_COLORS,
            text=data.Share.map('{:.1%}'.format), hover_data={"Profiles": True, "Group N": True, "Share": ":.1%"},
            labels={"Label": "Automation level and group size", "Share": "Share within automation level"})
        chart(fig.update_yaxes(range=[0, 1], tickformat=".0%"), 280)
        st.caption("The association is small: Cramér’s V = 0.019; chi-square p = 0.714 under its assumptions. This does not establish that automation has no effect on real hiring.")
        values_table(data[["Automation_Level", "Hiring label", "Profiles", "Group N", "Share"]].assign(Share=data.Share.map('{:.1%}'.format)), "Read automation and hiring composition")
    elif view == "Correlations":
        st.subheader("Weak linear relationships")
        st.caption("All 28 numeric pairs have |r|<0.055; nonlinear relationships are not ruled out.")
        corr = full[NUMERIC_COLUMNS].corr()
        names = ["Experience", "Risk score", "Demand", "Salary", "Growth", "Work hours", "Performance", "Satisfaction"]
        corr.columns = names; corr.index = names
        chart(px.imshow(corr, text_auto=".2f", zmin=-1, zmax=1, color_continuous_scale="RdBu_r", aspect="auto"), 360)
        values_table(corr.round(3), "Correlation values")
    else:
        st.subheader("Occupation accounts for a small share of variation")
        st.caption("Occupation grouping accounts for 1.15% of observed risk-score variation (eta squared). Unadjusted ANOVA p = 0.016 does not establish occupation-pair differences or causal effects.")
        st.warning("Exploratory only: sampling and data generation are unverified. These tests do not support labor-market inference.")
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
                marker=dict(size=10, color=[BLUE, TEAL]), line=dict(color="#C6DEF3"), text=["Training", "Test"], hovertemplate="%{text}: %{x:.3f}<extra></extra>"))
        chart(fig.update_xaxes(range=[-.1, 1], title="R² · blue training / teal test"), 330)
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
            color_continuous_scale="Blues", labels={"x": "Predicted label", "y": "Actual label", "color": mode}), 420)
        st.write("Recall: Growing 38.1%, Stable 34.2%, Declining 25.0%. The model distinguishes labels poorly.")
        st.table(display)
        st.caption("Transcribed from the team's test-set figure. Row supports: 202, 202, 196; diagonal sum: 195.")
    values_table(clf, "Read classification metrics and cross-validation")
    st.caption("One-sided binomial test against uniform chance (1/3): p = 0.682. This is not a paired comparison with the majority classifier. No fitted classifier was exported.")

def show_importance():
    st.subheader("Signed feature importance")
    target = st.selectbox("Prediction task", ["Hiring classification", "Risk regression"], key="importance_target")
    classification = target == "Hiring classification"
    source = load_table("feature_importance_classification.csv" if classification else "feature_importance_regression.csv")
    direction = st.selectbox("Features to display", ["Both tails (12)", "All 36 features", "Positive importance", "Negative importance"], key="importance_direction")
    imp = source.copy()
    if direction == "Both tails (12)":
        ordered = imp.sort_values("Importance")
        imp = pd.concat([ordered.head(6), ordered.tail(6)]).drop_duplicates("Feature")
    elif direction == "Positive importance":
        imp = imp.loc[imp.Importance.gt(0)]
    elif direction == "Negative importance":
        imp = imp.loc[imp.Importance.lt(0)]
    imp = imp.sort_values("Importance")
    imp = chart_page(imp, "Features on chart", "importance_page", size=12)
    factor = 100 if classification else 1
    fig = go.Figure(go.Scatter(x=imp.Importance * factor, y=imp.Feature.str.replace('_', ' '), mode="markers",
        marker=dict(size=8, color=BLUE), error_x=dict(type="data", array=imp.Std * factor)))
    bound = float(((source.Importance.abs() + source.Std) * factor).max()) * 1.1
    fig.add_vline(x=0, line_color=GRAY)
    chart(fig.update_xaxes(range=[-bound, bound], title="Accuracy change (percentage points)" if classification else "Change in R²"), min(340, len(imp) * 21 + 80))
    st.caption("Importance = original − shuffled score. Negative means shuffling improved the model; it does not mean job protection.")
    if classification:
        st.caption(f"{source.Importance.lt(-.01).sum()} of 36 features have mean importance below −1 accuracy percentage point. Years Experience is most negative (−1.733 points). Use Both tails to compare signs; all 36 values remain available below.")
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
    chart(px.imshow(standardized, text_auto=".1f", color_continuous_scale=[[0, "#168A99"], [.5, "#F5F9FD"], [1, "#2474C7"]], color_continuous_midpoint=0, aspect="auto", labels={"color": "Standardized mean"}), 280)
    st.caption("For display, each feature is standardized across the four exported cluster means; this is not the original fitted KMeans scaler. Raw values and sizes below.")
    values_table(profiles, "Cluster means and sizes")
    with st.expander("Cluster selection scores"):
        chart(px.line(x=list(range(2, 9)), y=[.246, .242, .270, .271, .286, .283, .280], markers=True,
        labels={"x": "Number of clusters (k)", "y": "Silhouette score"}).update_yaxes(range=[0, 1]), 240)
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
    view = st.segmented_control("Methods view", ["Data browser", "Sources", "Model details", "Composition"], default="Data browser", key="methods_view")
    if view == "Data browser":
        scope(f"{len(frame):,} profiles selected · table and CSV follow filters, search, and columns")
        left, right = st.columns([2, 1])
        with left:
            search = st.text_input("Search occupation, industry, country, or skills", placeholder="Search profiles or skills…", key="data_search", label_visibility="collapsed")
        with right:
            with st.expander("Columns"):
                columns = st.multiselect("Columns to show and download", full.columns.tolist(), default=["Job_Title", "Industry", "Country", "AI_Replacement_Risk", "Average_Salary_USD", "Required_Skills"], key="data_columns")
        display = frame
        if search:
            display = frame.loc[frame[["Job_Title", "Industry", "Country", "Required_Skills"]].apply(lambda col: col.str.contains(search, case=False, regex=False)).any(axis=1)]
        st.caption(f"{len(display):,} matching profiles · {len(columns)} columns")
        st.dataframe(display[columns], height=280, hide_index=True, width="stretch")
        left, right = st.columns(2)
        with left:
            if columns:
                st.download_button("Profiles CSV", display[columns].to_csv(index=False).encode('utf-8'), "ai_jobs_selected_profiles.csv", "text/csv", key="download_profiles", help="Matches the selected profiles, search, and visible columns.")
            else:
                st.info("Choose at least one column to enable the profile download.")
        with right:
            st.download_button("Statistical diagnostics CSV", evidence().to_csv(index=False).encode('utf-8'), "ai_jobs_statistical_evidence.csv", "text/csv", key="download_statistics", help="Full-file statistics, including labeled six-test sensitivity adjustments; profile filters do not apply.")
        st.caption("Diagnostics CSV always uses the full file; Profiles CSV matches this table.")
    elif view == "Sources":
        st.subheader("Data lineage & definitions")
        st.caption("Original CSV → team cleaning → dashboard summaries. Risk scores were supplied, not generated by the dashboard's model.")
        st.dataframe(pd.DataFrame([
            ["Risk, demand, salary, growth, hiring labels", "Original CSV", "Estimation and collection methods unknown"],
            ["Bands, quartiles, skill flags", "Cleaning notebook, cell 15", "Derived definitions; not extra observations"],
            ["Counts, means, shares, correlations, tests", "clean_data.csv", "Equal profile weights; scope labeled"],
            ["Model metrics and importance", "Modeling exports", "Original evaluation; rounded metrics; no retraining"],
        ], columns=["Information", "Source", "Interpretation"]), height=180, hide_index=True, width="stretch")
        st.caption("Single snapshot: 2026 hiring labels and 2030 projections are separate attributes, not a time series. Original URL, sampling, estimation, and generation methods are unknown. Synthetic-looking distributions do not prove synthetic origin. Findings cannot establish AI's causal employment effects.")
        with st.expander("Cleaning checks & derived fields"):
            st.write("3,000 rows retained; 20 original columns expanded to 42. No missing cells, duplicate rows/IDs, or IQR outliers across eight numeric fields. These checks do not establish authenticity or representativeness.")
            st.write("Risk: Low ≤0.35; Medium >0.35 to ≤0.65; High >0.65. Experience: 0–5, 6–15, 16–25. Salary bands retain full-file quartiles after filtering. Skill flags encode parsed requirements. These exact cleaning-code boundaries supersede the dictionary's approximate wording.")
        with st.expander("Data dictionary"):
            st.dataframe(load_table("data_dictionary.csv"), height=280, hide_index=True, width="stretch")
    elif view == "Model details":
        st.subheader("Inputs & evaluation parameters")
        st.caption("36 inputs per task: ordered education/automation/AI use, one-hot nominal fields, standardized numerics. Regression includes hiring label; classification includes supplied risk—those indicators must be known at prediction time.")
        st.dataframe(pd.DataFrame([["RF regression", "200 trees; leaf minimum 5; seed 42"], ["RF classification", "300 trees; leaf minimum 5; seed 42"],
            ["Logistic Regression", "max_iter=1000"], ["Cross-validation", "5 shuffled folds; seed 42; full file"]], columns=["Procedure", "Parameters"]), height=180, hide_index=True, width="stretch")
        with st.expander("Feature exclusions & saved artifacts"):
            st.write("IDs are excluded. Skill text becomes 18 flags plus count. Risk_Group is omitted to avoid target leakage; experience/salary groups duplicate numeric fields.")
            st.write("The saved regression pipeline was refitted on all rows (scikit-learn 1.9.1). Its defaults combine zero skill flags with Skill_Count=4—an inconsistent profile. It is not loaded here. No fitted classifier or clustering pipeline was exported.")
    else:
        scope("Full-file composition · sidebar filters do not apply")
        field = st.selectbox("Profile attribute", ["AI_Tool_Usage", "Remote_Work_Possibility", "Company_Size", "Work_Hours_Per_Week", "Performance_Score", "Job_Satisfaction", "Years_Experience"], format_func=lambda x: x.replace('_', ' '))
        if pd.api.types.is_numeric_dtype(full[field]):
            chart(px.histogram(full, x=field, nbins=25, labels={field: field.replace('_', ' ')}).update_yaxes(title="Profiles"), 280)
        else:
            counts = full[field].value_counts().rename_axis(field).reset_index(name="Profiles")
            chart(px.bar(counts, x=field, y="Profiles", category_orders={"AI_Tool_Usage": ["Low", "Moderate", "High"]}, labels={field: field.replace('_', ' ')}), 280)
        st.caption("Composition is optional context; balanced categories alone do not establish independent variables or synthetic origin.")

try:
    full = load_data()
except (OSError, ValueError) as exc:
    st.error(f"Could not load dashboard data: {exc}")
    st.stop()
st.markdown('<div class="topbar"><h1>AI Impact on Jobs</h1><span>DAMG6105 Data Science Eng with Python</span></div>', unsafe_allow_html=True)
context, definitions = st.columns([4, 1.25], vertical_alignment="center")
with context:
    st.markdown('<div class="source-note">Supplied dataset · Scores are not validated personal probabilities.</div>', unsafe_allow_html=True)
with definitions:
    with st.popover("Metric guide", width="stretch"):
        st.markdown("**What the numbers mean**")
        st.write("3,000 supplied profiles. Risk scores came from the original CSV; their estimation method is undocumented. The dashboard does not generate personal predictions.")
        st.write("Occupation effect is the share of observed risk-score variance between occupations. Correlation summarizes linear relationships. Model results use the team’s exported evaluation; compare them with the baseline.")
        st.caption("Full definitions, sources, and parameters: Methods & data → Sources / Model details.")
navigation_tabs = st.tabs(PAGES, key="navigation_v3", on_change="rerun")
page = {"Profiles": "Explore profiles", "Skills": "Skills & upskilling", "Evidence": "Test the evidence"}.get(st.session_state.navigation_v3, st.session_state.navigation_v3)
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
    st.markdown("#### Filters")
    if filterable:
        st.caption("Blank = all values.")
        st.button("Reset filters", on_click=reset_filters, width="stretch", key="reset")
        selections = {}
        for column in FILTER_COLUMNS:
            if f"selection_{column}" not in st.session_state:
                st.session_state[f"selection_{column}"] = st.session_state.saved_filters[column]
        for column in ["Country", "Industry"]:
            selections[column] = st.multiselect(LABELS[column], sorted(full[column].unique()), placeholder="All values", key=f"selection_{column}", on_change=save_filter, args=(column,))
        with st.expander("More filters"):
            for column in ["Job_Title", "Education_Level", "Risk_Group"]:
                options = EDUCATION_ORDER if column == "Education_Level" else RISK_ORDER if column == "Risk_Group" else sorted(full[column].unique())
                selections[column] = st.multiselect(LABELS[column], options, placeholder="All values", key=f"selection_{column}", on_change=save_filter, args=(column,))
        frame = filter_data(full, resolve_filter_selections(full, selections))
        st.caption(f"{len(frame):,} / {len(full):,} profiles")
        if selections['Risk_Group']:
            st.caption("Risk-band selection restricts the outcome being compared.")
    else:
        frame = full
        st.caption("Full dataset. Open Profiles, Skills, or Data to filter.")
with next(tab for tab in navigation_tabs if tab.open):
    if page == "Overview":
        scope("Full dataset · 3,000 profiles")
        show_overview(full)
    elif page == "Test the evidence":
        scope("Full dataset / original evaluation · filters do not apply")
        show_evidence(full)
    elif page == "Methods & data":
        show_methods(frame, full)
    else:
        scope(f"Selected profiles · {len(frame):,} of {len(full):,} ({len(frame)/len(full):.1%}) · filters applied")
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
st.caption("Supplied profiles · Descriptive academic exploration")
