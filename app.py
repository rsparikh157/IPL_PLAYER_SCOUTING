from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from scipy import stats

st.set_page_config(page_title="IPL Player Scout", page_icon="🏏", layout="wide")
st.title("🏏 IPL Player Scout")
st.caption("Player performance, comparison and scouting insights from historical IPL data.")

REQUIRED_FILES = [
    "player_stats.csv", "batting_innings.csv", "bowling_innings.csv",
    "batting_career.csv", "bowling_career.csv"
]
DATA_DIRS = [Path("data/processed_data"), Path("data")]


def find_data_dir():
    for folder in DATA_DIRS:
        if all((folder / filename).exists() for filename in REQUIRED_FILES):
            return folder
    return None


@st.cache_data(show_spinner="Loading IPL datasets...")
def load_data(folder):
    folder = Path(folder)
    return {
        "players": pd.read_csv(folder / "player_stats.csv"),
        "batting": pd.read_csv(folder / "batting_innings.csv"),
        "bowling": pd.read_csv(folder / "bowling_innings.csv"),
        "batting_career": pd.read_csv(folder / "batting_career.csv"),
        "bowling_career": pd.read_csv(folder / "bowling_career.csv"),
    }


data_dir = find_data_dir()
if data_dir is None:
    st.error("IPL datasets were not found.")
    st.markdown(
        "Expected folder structure:\n\n"
        "    data/processed_data/player_stats.csv\n"
        "    data/processed_data/batting_innings.csv\n"
        "    data/processed_data/bowling_innings.csv\n"
        "    data/processed_data/batting_career.csv\n"
        "    data/processed_data/bowling_career.csv"
    )
    st.info("Add the five processed CSV files to data/processed_data/ to start the app.")
    st.stop()

try:
    datasets = load_data(str(data_dir))
except Exception as exc:
    st.error(f"Unable to load datasets: {exc}")
    st.stop()

players = datasets["players"]
batting = datasets["batting"]
bowling = datasets["bowling"]

required_columns = {
    "player", "matches", "innings_batting", "total_runs",
    "batting_average", "strike_rate", "innings_bowling",
    "total_wickets", "economy", "player_role"
}
missing = required_columns - set(players.columns)
if missing:
    st.error("player_stats.csv is missing columns: " + ", ".join(sorted(missing)))
    st.stop()

for column in ["player"]:
    players[column] = players[column].astype(str).str.strip()
batting["batter"] = batting["batter"].astype(str).str.strip()
bowling["bowler"] = bowling["bowler"].astype(str).str.strip()
players["player_role"] = players["player_role"].fillna("Unclassified")

player_names = sorted(players["player"].dropna().unique().tolist())
if len(player_names) < 2:
    st.error("At least two players are required.")
    st.stop()


def get_player(name):
    row = players.loc[players["player"] == name]
    return None if row.empty else row.iloc[0]


def get_batting(name):
    return batting.loc[batting["batter"] == name].copy()


def get_bowling(name):
    return bowling.loc[bowling["bowler"] == name].copy()


def career_table(name1, name2):
    p1, p2 = get_player(name1), get_player(name2)
    metrics = [
        ("Matches Played", "matches"),
        ("Batting Innings", "innings_batting"),
        ("Total Runs", "total_runs"),
        ("Batting Average", "batting_average"),
        ("Batting Strike Rate", "strike_rate"),
        ("Fours", "total_fours"),
        ("Sixes", "total_sixes"),
        ("Bowling Innings", "innings_bowling"),
        ("Wickets Taken", "total_wickets"),
        ("Runs Conceded per Over", "economy"),
        ("Runs Conceded per Wicket", "bowling_average"),
        ("Balls per Wicket", "bowling_strike_rate"),
    ]
    rows = []
    for label, col in metrics:
        rows.append({
            "Career Metric": label,
            name1: p1.get(col, np.nan),
            name2: p2.get(col, np.nan),
        })
    return pd.DataFrame(rows).set_index("Career Metric")


def batting_profile(data):
    runs = pd.to_numeric(data["runs"], errors="coerce").dropna()
    if runs.empty:
        return None
    mean = runs.mean()
    sd = runs.std()
    return {
        "Innings": len(runs),
        "Average Runs per Innings": mean,
        "Typical Innings Score": runs.median(),
        "Variation in Scores": sd,
        "25th Percentile": runs.quantile(0.25),
        "75th Percentile": runs.quantile(0.75),
        "Highest Score": runs.max(),
        "Lowest Score": runs.min(),
        "Relative Scoring Variation (%)": sd / mean * 100 if mean else np.nan,
    }


def bowling_profile(data):
    if data.empty:
        return None
    result = {"Bowling Innings": len(data)}
    for col, label, method in [
        ("wickets", "Average Wickets per Innings", "mean"),
        ("wickets", "Typical Wickets per Innings", "median"),
        ("wickets", "Variation in Wickets", "std"),
        ("economy", "Average Runs Conceded per Over", "mean"),
        ("economy", "Typical Runs Conceded per Over", "median"),
        ("bowling_average", "Mean Innings Bowling Average", "mean"),
        ("bowling_strike_rate", "Mean Innings Balls per Wicket", "mean"),
    ]:
        if col in data.columns:
            values = pd.to_numeric(data[col], errors="coerce").dropna()
            if not values.empty:
                result[label] = getattr(values, method)()
    return result


def welch_test(data1, data2):
    x = pd.to_numeric(data1["runs"], errors="coerce").dropna()
    y = pd.to_numeric(data2["runs"], errors="coerce").dropna()
    if len(x) < 2 or len(y) < 2:
        return None
    t_stat, p_value = stats.ttest_ind(x, y, equal_var=False)
    difference = x.mean() - y.mean()
    n1, n2 = len(x), len(y)
    v1, v2 = x.var(ddof=1), y.var(ddof=1)
    se = np.sqrt(v1 / n1 + v2 / n2)
    df = (v1 / n1 + v2 / n2) ** 2 / (
        (v1 / n1) ** 2 / (n1 - 1) + (v2 / n2) ** 2 / (n2 - 1)
    )
    margin = stats.t.ppf(0.975, df) * se
    return {
        "t": t_stat, "p": p_value, "difference": difference,
        "low": difference - margin, "high": difference + margin,
        "mean1": x.mean(), "mean2": y.mean(), "n1": n1, "n2": n2
    }


def show_batting(name1, name2):
    d1, d2 = get_batting(name1), get_batting(name2)
    if d1.empty or d2.empty:
        st.warning("Insufficient batting-innings data for both players.")
        return

    st.subheader("Batting performance")
    profile = pd.DataFrame({
        name1: batting_profile(d1),
        name2: batting_profile(d2)
    })
    st.dataframe(profile.round(2), use_container_width=True)

    combined = pd.concat([
        d1.assign(Player=name1), d2.assign(Player=name2)
    ], ignore_index=True)

    c1, c2 = st.columns(2)
    with c1:
        fig = px.box(combined, x="Player", y="runs", color="Player",
                     points="outliers", title="Runs scored per innings",
                     labels={"runs": "Runs", "Player": ""})
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        fig = px.histogram(combined, x="runs", color="Player",
                           barmode="overlay", opacity=0.65, nbins=25,
                           title="Innings score distribution",
                           labels={"runs": "Runs", "count": "Innings"})
        st.plotly_chart(fig, use_container_width=True)

    averages = combined.groupby("Player")["runs"].agg(
        Average="mean", Median="median"
    ).reset_index()
    fig = px.bar(averages, x="Player", y=["Average", "Median"],
                 barmode="group", title="Average vs typical innings score",
                 labels={"value": "Runs", "variable": "Measure", "Player": ""})
    st.plotly_chart(fig, use_container_width=True)

    if "strike_rate" in combined.columns:
        fig = px.box(combined, x="Player", y="strike_rate", color="Player",
                     points="outliers", title="Batting strike rate per innings",
                     labels={"strike_rate": "Strike rate", "Player": ""})
        st.plotly_chart(fig, use_container_width=True)

    boundary_cols = [c for c in ["fours", "sixes"] if c in combined.columns]
    if boundary_cols:
        boundary = combined.groupby("Player")[boundary_cols].mean().reset_index()
        fig = px.bar(boundary, x="Player", y=boundary_cols, barmode="group",
                     title="Average boundaries per innings",
                     labels={"value": "Average per innings", "variable": "Boundary"})
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("**Average-runs statistical comparison**")
    result = welch_test(d1, d2)
    if result:
        a, b, c = st.columns(3)
        a.metric(f"{name1} average", f"{result['mean1']:.2f}")
        b.metric(f"{name2} average", f"{result['mean2']:.2f}")
        c.metric("Difference in averages", f"{result['difference']:.2f}")
        a, b = st.columns(2)
        a.metric("P-value", f"{result['p']:.6f}")
        b.metric("95% confidence interval",
                 f"({result['low']:.2f}, {result['high']:.2f})")
        if result["p"] < 0.05:
            st.success("The observed difference is statistically significant at the 5% level.")
        else:
            st.info("The observed difference is not statistically significant at the 5% level.")
        st.caption(
            f"Welch two-sample t-test · {result['n1']} and {result['n2']} innings. "
            "The test treats innings as independent; repeated innings from the same "
            "player and match-level dependence are not modelled."
        )


def show_bowling(name1, name2):
    d1, d2 = get_bowling(name1), get_bowling(name2)
    if d1.empty or d2.empty:
        st.warning("Insufficient bowling-innings data for both players.")
        return

    st.subheader("Bowling performance")
    profile = pd.DataFrame({
        name1: bowling_profile(d1),
        name2: bowling_profile(d2)
    })
    st.dataframe(profile.round(2), use_container_width=True)

    combined = pd.concat([
        d1.assign(Player=name1), d2.assign(Player=name2)
    ], ignore_index=True)

    c1, c2 = st.columns(2)
    with c1:
        fig = px.box(combined, x="Player", y="wickets", color="Player",
                     points="outliers", title="Wickets taken per bowling innings",
                     labels={"wickets": "Wickets", "Player": ""})
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        fig = px.box(combined, x="Player", y="economy", color="Player",
                     points="outliers", title="Runs conceded per over",
                     labels={"economy": "Economy rate", "Player": ""})
        st.plotly_chart(fig, use_container_width=True)

    wicket_means = combined.groupby("Player")["wickets"].mean().reset_index()
    fig = px.bar(wicket_means, x="Player", y="wickets",
                 title="Average wickets per bowling innings",
                 labels={"wickets": "Average wickets", "Player": ""})
    st.plotly_chart(fig, use_container_width=True)

    if "bowling_strike_rate" in combined.columns:
        fig = px.box(combined, x="Player", y="bowling_strike_rate", color="Player",
                     points="outliers", title="Balls bowled per wicket",
                     labels={"bowling_strike_rate": "Balls per wicket", "Player": ""})
        st.plotly_chart(fig, use_container_width=True)

    st.caption(
        "Innings-level bowling averages and balls-per-wicket are descriptive averages, "
        "not weighted career figures."
    )


# Sidebar controls
st.sidebar.header("Player selection")
default1 = player_names.index("V Kohli") if "V Kohli" in player_names else 0
default2_name = "RG Sharma" if "RG Sharma" in player_names else player_names[1]
default2 = player_names.index(default2_name)
name1 = st.sidebar.selectbox("First player", player_names, index=default1)
name2 = st.sidebar.selectbox("Second player", player_names, index=default2)
st.sidebar.divider()
st.sidebar.caption("Historical IPL player data · Role-aware comparisons")

# Overview
st.header("Project overview")
a, b, c, d = st.columns(4)
a.metric("Players covered", f"{players['player'].nunique():,}")
b.metric("Batting innings", f"{len(batting):,}")
c.metric("Bowling innings", f"{len(bowling):,}")
d.metric("Playing roles", f"{players['player_role'].nunique():,}")

role_counts = players["player_role"].value_counts().rename_axis(
    "Playing role"
).reset_index(name="Players")
fig = px.bar(role_counts, x="Playing role", y="Players", color="Playing role",
             title="Player role distribution")
st.plotly_chart(fig, use_container_width=True)

st.divider()
st.header("Player comparison")
if name1 == name2:
    st.warning("Choose two different players.")
else:
    p1, p2 = get_player(name1), get_player(name2)
    role1, role2 = p1["player_role"], p2["player_role"]
    left, right = st.columns(2)
    left.markdown(f"**{name1}**  \nPlaying role: **{role1}**")
    right.markdown(f"**{name2}**  \nPlaying role: **{role2}**")

    st.subheader("Career statistics")
    st.dataframe(career_table(name1, name2).round(2), use_container_width=True)

    if role1 != role2:
        st.warning(
            "These players have different playing roles. Career figures are shown, "
            "but role-specific comparisons are hidden because some metrics are "
            "not directly comparable."
        )
    else:
        if role1 in ["Batter", "All-rounder"]:
            show_batting(name1, name2)
        if role1 in ["Bowler", "All-rounder"]:
            show_bowling(name1, name2)

st.divider()
st.caption(
    "IPL Player Scout · Python, Pandas, SciPy, Plotly and Streamlit · "
    "For analytical and educational use."
)
