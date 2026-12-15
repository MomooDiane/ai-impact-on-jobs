"""Small, testable transformations shared by dashboard views."""
from pathlib import Path

import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parent
FILTER_COLUMNS = ("Country", "Industry", "Job_Title", "Education_Level", "Risk_Group")
RISK_ORDER = ["Low", "Medium", "High"]
EDUCATION_ORDER = ["High School", "Bachelor", "Master", "PhD"]
NUMERIC_COLUMNS = [
    "Years_Experience", "AI_Replacement_Risk", "Future_Demand_Score", "Average_Salary_USD",
    "Job_Growth_2030", "Work_Hours_Per_Week", "Performance_Score", "Job_Satisfaction",
]
AUTOMATION_ORDER = ["Low", "Medium", "High"]
HIRING_ORDER = ["Growing", "Stable", "Declining"]


def read_data():
    frame = pd.read_csv(ROOT / "data" / "clean_data.csv")
    required = set(FILTER_COLUMNS) | set(NUMERIC_COLUMNS) | {
        "Employee_ID", "Upskilling_Needed", "Required_Skills", "Automation_Level",
        "Hiring_Trend_2026", "AI_Tool_Usage", "Company_Size", "Remote_Work_Possibility", "Skill_Count",
    }
    if not required.issubset(frame.columns):
        raise ValueError("The cleaned dataset is missing dashboard columns.")
    if frame.empty or frame[list(required)].isna().any().any():
        raise ValueError("The cleaned dataset is empty or contains missing dashboard values.")
    if frame.Employee_ID.duplicated().any():
        raise ValueError("Profile identifiers must be unique.")
    for column in NUMERIC_COLUMNS:
        if not pd.api.types.is_numeric_dtype(frame[column]):
            raise ValueError(f"{column} must contain numeric values.")
    for column in ("AI_Replacement_Risk", "Future_Demand_Score"):
        if not frame[column].between(0, 1).all():
            raise ValueError(f"{column} must be a score between 0 and 1.")
    return frame


def filter_data(frame, selections):
    mask = pd.Series(True, index=frame.index)
    for column, values in selections.items():
        # Empty selection deliberately means zero records, not all records.
        mask &= frame[column].isin(values)
    return frame.loc[mask].copy()


def summarize_groups(frame, column):
    return frame.groupby(column, observed=True).agg(
        Profiles=("Employee_ID", "size"),
        Risk=("AI_Replacement_Risk", "mean"),
        Risk_SD=("AI_Replacement_Risk", "std"),
        Risk_Q1=("AI_Replacement_Risk", lambda x: x.quantile(.25)),
        Risk_Q3=("AI_Replacement_Risk", lambda x: x.quantile(.75)),
        Demand=("Future_Demand_Score", "mean"),
        Median_salary=("Average_Salary_USD", "median"),
        Growth=("Job_Growth_2030", "mean"),
    ).reset_index().sort_values("Risk", ascending=False)


def skill_summary(frame):
    skills = frame[["Employee_ID", "Required_Skills", "AI_Replacement_Risk", "Upskilling_Needed"]].copy()
    skills["Skill"] = skills.Required_Skills.str.split(r",\s*")
    skills = skills.explode("Skill")
    skills = skills.drop_duplicates(["Employee_ID", "Skill"])
    skills["Upskilling"] = skills.Upskilling_Needed.eq("Yes")
    result = skills.groupby("Skill").agg(
        Profiles=("Employee_ID", "nunique"),
        Mean_risk=("AI_Replacement_Risk", "mean"),
        Upskilling_share=("Upskilling", "mean"),
    ).reset_index()
    result["Share"] = result.Profiles / len(frame) if len(frame) else 0.0
    return result.sort_values("Profiles", ascending=False)


def statistical_evidence(frame):
    rows = []
    for group, outcome, label in [
        ("Job_Title", "AI_Replacement_Risk", "AI risk by job title"),
        ("Industry", "AI_Replacement_Risk", "AI risk by industry"),
        ("Education_Level", "Average_Salary_USD", "Salary by education"),
    ]:
        groups = [g[outcome] for _, g in frame.groupby(group)]
        result = stats.f_oneway(*groups)
        grand_mean = frame[outcome].mean()
        between = sum(len(g) * (g.mean() - grand_mean) ** 2 for g in groups)
        total = ((frame[outcome] - grand_mean) ** 2).sum()
        rows.append({"Question": label, "Test": "One-way ANOVA", "Statistic": result.statistic,
                     "p-value": result.pvalue, "Effect size": between / total, "Effect measure": "Eta squared"})
    table = pd.crosstab(frame.Automation_Level, frame.Hiring_Trend_2026)
    chi, p, _, _ = stats.chi2_contingency(table)
    rows.append({"Question": "Automation vs hiring trend", "Test": "Chi-square", "Statistic": chi,
                 "p-value": p, "Effect size": (chi / (table.values.sum() * (min(table.shape) - 1))) ** 0.5,
                 "Effect measure": "Cramér's V"})
    for outcome, label in [("Average_Salary_USD", "AI risk vs salary"), ("Job_Growth_2030", "AI risk vs projected growth")]:
        r, p = stats.pearsonr(frame.AI_Replacement_Risk, frame[outcome])
        rows.append({"Question": label, "Test": "Pearson correlation", "Statistic": r,
                     "p-value": p, "Effect size": r, "Effect measure": "Pearson r"})
    result = pd.DataFrame(rows)
    # Sensitivity analysis treating the six EDA tests as one family, not a
    # retroactively asserted preregistered analysis plan.
    count = len(result)
    result["Bonferroni p (six tests)"] = (result["p-value"] * count).clip(upper=1)
    ordered = result["p-value"].sort_values()
    adjusted = (ordered * pd.Series(range(count, 0, -1), index=ordered.index)).cummax().clip(upper=1)
    result["Holm p (six tests)"] = adjusted.reindex(result.index)
    return result


def resolve_filter_selections(frame, selections):
    """UI uses blank = all; the lower-level filter_data retains empty = none."""
    return {column: values if values else frame[column].unique().tolist()
            for column, values in selections.items()}


def automation_hiring(frame):
    counts = pd.crosstab(frame.Automation_Level, frame.Hiring_Trend_2026).reindex(
        index=AUTOMATION_ORDER, columns=HIRING_ORDER, fill_value=0)
    # Omit levels with no observations: an empty group is not a zero-percent rate.
    counts = counts.loc[counts.sum(axis=1).gt(0)]
    result = counts.reset_index().melt(id_vars="Automation_Level", var_name="Hiring label", value_name="Profiles")
    result["Group N"] = result.Automation_Level.map(counts.sum(axis=1))
    result["Share"] = result.Profiles / result["Group N"]
    return result


def upskilling_by_automation(frame):
    result = frame.assign(Needs_upskilling=frame.Upskilling_Needed.eq("Yes")).groupby(
        "Automation_Level").agg(Profiles=("Employee_ID", "size"), Share=("Needs_upskilling", "mean"))
    return result.reindex([x for x in AUTOMATION_ORDER if x in result.index]).reset_index()
