"""
charts.py
Location: utils/charts.py
Purpose: Build all Plotly charts used in the Streamlit dashboard with a black & white / grayscale theme and Calibri font.
"""

import plotly.graph_objects as go
import plotly.express as px
import pandas as pd


PALETTE = {
    "primary":   "#FFFFFF",
    "secondary": "#CCCCCC",
    "success":   "#FFFFFF",
    "warning":   "#888888",
    "danger":    "#444444",
    "bg":        "#000000",
    "card":      "#0D0D0D",
    "text":      "#FFFFFF",
    "grid":      "#222222",
}

PLOTLY_THEME = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color=PALETTE["text"], family="Calibri, sans-serif"),
    margin=dict(l=20, r=20, t=40, b=20),
)


def gauge_chart(score: int, title: str = "ATS Score") -> go.Figure:
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        title={"text": title, "font": {"size": 18, "color": PALETTE["text"]}},
        gauge={
            "axis": {"range": [0, 100], "tickcolor": PALETTE["text"],
                     "tickfont": {"color": PALETTE["text"]}},
            "bar": {"color": "#FFFFFF"},
            "bgcolor": "#111111",
            "bordercolor": PALETTE["grid"],
            "steps": [
                {"range": [0,  50], "color": "#222222"},
                {"range": [50, 75], "color": "#444444"},
                {"range": [75, 100],"color": "#666666"},
            ],
        },
        number={"font": {"size": 40, "color": "#FFFFFF"}, "suffix": "/100"},
    ))
    fig.update_layout(height=280, **PLOTLY_THEME)
    return fig


def score_breakdown_bar(breakdown: dict) -> go.Figure:
    max_weights = {
        "Contact Info": 10, "Sections Present": 20, "Power Keywords": 15,
        "Resume Length": 10, "Skill Count": 15, "Quantified Impact": 15,
        "Format Quality": 5,  "Education": 5,  "Projects": 5,
    }
    categories = list(breakdown.keys())
    scores     = list(breakdown.values())
    maxes      = [max_weights.get(c, 10) for c in categories]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=scores,
        y=categories,
        orientation="h",
        marker_color="#FFFFFF",
        text=[f"{s}/{m}" for s, m in zip(scores, maxes)],
        textposition="outside",
        textfont={"color": PALETTE["text"]},
        hovertemplate="%{y}: %{x}<extra></extra>",
        name="Score",
    ))
    fig.add_trace(go.Bar(
        x=maxes,
        y=categories,
        orientation="h",
        marker_color="#222222",
        marker_opacity=0.3,
        hoverinfo="skip",
        name="Max",
    ))
    fig.update_layout(
        title="Score Breakdown by Category",
        barmode="overlay",
        xaxis=dict(range=[0, 22], gridcolor=PALETTE["grid"]),
        yaxis=dict(autorange="reversed"),
        showlegend=False,
        height=360,
        **PLOTLY_THEME,
    )
    return fig


def skill_sunburst(skills_by_category: dict) -> go.Figure:
    labels, parents, values = ["Skills"], [""], [0]
    color_seq = ["#FFFFFF", "#EEEEEE", "#DDDDDD", "#CCCCCC", "#BBBBBB", "#AAAAAA", "#999999", "#888888", "#777777", "#666666"]

    for i, (cat, skills) in enumerate(skills_by_category.items()):
        if not skills:
            continue
        labels.append(cat)
        parents.append("Skills")
        values.append(len(skills))
        for skill in skills:
            labels.append(skill.title())
            parents.append(cat)
            values.append(1)

    if len(labels) <= 1:
        return go.Figure()

    fig = go.Figure(go.Sunburst(
        labels=labels,
        parents=parents,
        values=values,
        branchvalues="total",
        hovertemplate="%{label}<br>%{value} skill(s)<extra></extra>",
        insidetextorientation="radial",
        marker=dict(
            colors=color_seq * ((len(labels) // len(color_seq)) + 1),
            line=dict(color="#000000", width=1),
        ),
    ))
    fig.update_layout(
        title="Skills by Category",
        height=420,
        **PLOTLY_THEME,
    )
    return fig


def skills_radar(present_skills: list, required_skills: list, role: str) -> go.Figure:
    """Radar chart comparing user skills vs required skills for a role."""
    if not required_skills:
        return go.Figure()

    categories = required_skills[:8]  # Limit to 8 for readability
    user_vals  = [1 if s in present_skills else 0 for s in categories]
    req_vals   = [1] * len(categories)

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=req_vals,
        theta=categories,
        fill="toself",
        name="Required",
        line_color="#444444",
        fillcolor="#444444",
        opacity=0.2,
    ))
    fig.add_trace(go.Scatterpolar(
        r=user_vals,
        theta=categories,
        fill="toself",
        name="Your Skills",
        line_color="#FFFFFF",
        fillcolor="#FFFFFF",
        opacity=0.5,
    ))
    fig.update_layout(
        polar=dict(
            radialaxis=dict(visible=True, range=[0, 1],
                            gridcolor=PALETTE["grid"], tickfont=dict(color=PALETTE["text"])),
            angularaxis=dict(gridcolor=PALETTE["grid"]),
            bgcolor="rgba(0,0,0,0)",
        ),
        title=f"Skill Match: {role}",
        showlegend=True,
        height=380,
        **PLOTLY_THEME,
    )
    return fig


def jd_match_donut(similarity: float) -> go.Figure:
    gap = round(100 - similarity, 2)
    fig = go.Figure(go.Pie(
        values=[similarity, gap],
        labels=["Matched", "Gap"],
        hole=0.65,
        marker_colors=["#FFFFFF", "#222222"],
        textinfo="none",
        hovertemplate="%{label}: %{value}%<extra></extra>",
    ))
    fig.add_annotation(
        text=f"<b>{similarity}%</b>",
        x=0.5, y=0.5,
        font_size=26,
        font_color=PALETTE["text"],
        showarrow=False,
    )
    fig.update_layout(
        title="JD Match Score",
        showlegend=True,
        height=300,
        **PLOTLY_THEME,
    )
    return fig


def career_match_bar(recommendations: list) -> go.Figure:
    top = recommendations[:8]
    roles = [r["role"] for r in top]
    scores = [r["match_percentage"] for r in top]

    fig = go.Figure(go.Bar(
        x=scores,
        y=roles,
        orientation="h",
        marker_color="#FFFFFF",
        text=[f"{s}%" for s in scores],
        textposition="outside",
        textfont={"color": PALETTE["text"]},
        hovertemplate="%{y}: %{x}%<extra></extra>",
    ))
    fig.update_layout(
        title="Career Role Match (%)",
        xaxis=dict(range=[0, 115], gridcolor=PALETTE["grid"]),
        yaxis=dict(autorange="reversed"),
        height=360,
        **PLOTLY_THEME,
    )
    return fig


def history_line(analyses: list) -> go.Figure | None:
    if len(analyses) < 2:
        return None
    df = pd.DataFrame([
        {"date": a["created_at"][:10], "score": a["ats_score"]}
        for a in analyses
    ])
    fig = px.line(
        df, x="date", y="score",
        markers=True,
        title="ATS Score Over Time",
        labels={"date": "Date", "score": "ATS Score"},
        color_discrete_sequence=[PALETTE["primary"]],
    )
    fig.update_traces(marker=dict(size=8, color="#FFFFFF"))
    fig.update_layout(
        yaxis=dict(range=[0, 105], gridcolor=PALETTE["grid"]),
        xaxis=dict(gridcolor=PALETTE["grid"]),
        height=300,
        **PLOTLY_THEME,
    )
    return fig
