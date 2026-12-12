# 🏏 IPL Player Scouting & Performance Intelligence System

A Python-based cricket analytics project that transforms historical IPL ball-by-ball data into meaningful player performance insights through statistical analysis, visualization, and interactive player comparisons.

## 📌 Project Overview

Traditional cricket statistics such as batting average, strike rate, and economy provide useful performance indicators, but they do not tell the complete story.

This project explores player performance at both career and innings levels, evaluates consistency, and applies statistical methods to compare players more meaningfully.

The system is designed to support role-aware comparisons between batters, bowlers, and all-rounders.

## 🎯 Project Objectives

- Analyze individual IPL player performances across seasons.
- Calculate career-level batting and bowling statistics.
- Evaluate consistency and variation in innings-level performance.
- Compare players using role-appropriate metrics.
- Apply statistical hypothesis testing and confidence intervals.
- Build an interactive player search and comparison system.
- Present analytical results through cricket-friendly summaries and visualizations.

## 📊 Dataset

**Source:** [Cricsheet](https://cricsheet.org/)

The project uses historical IPL ball-by-ball data covering 1,243 matches.

### Processed Dataset Summary

| Dataset | Records |
|---|---:|
| Player statistics | 807 players |
| Batting innings | 18,768 |
| Bowling innings | 14,700 |
| Batting career records | 739 |
| Bowling career records | 578 |

The raw delivery-level data was processed into structured datasets for player-level and innings-level analysis.

## ⚙️ Key Features

### 1. Career Performance Analysis
- Total runs and wickets
- Batting average and strike rate
- Bowling economy and bowling average
- Boundaries, matches, and other career indicators

### 2. Batting Performance Analysis
- Innings-level run distributions
- Mean and median scoring performance
- Batting strike-rate distributions
- Boundary-scoring patterns
- Performance consistency analysis

### 3. Bowling Performance Analysis
- Wicket-taking performance
- Economy and bowling average
- Bowling strike rate
- Innings-level consistency analysis

### 4. Role-Aware Player Comparison

The system classifies players into:
- Batter
- Bowler
- All-rounder
- Unclassified

Comparisons use relevant metrics according to player roles, helping avoid misleading cross-role evaluations.

### 5. Statistical Analysis

Statistical methods used include:

- Descriptive statistics
- Mean, median, and standard deviation
- Variance and coefficient of variation
- Probability distributions
- Pearson and Spearman correlation
- Hypothesis testing
- Welch's independent two-sample t-test
- 95% confidence intervals

These methods help investigate performance patterns and differences rather than relying only on career totals.

### 6. Interactive Player Comparison

Users can search for IPL players and compare their career statistics and performance.

The system supports batter-to-batter, bowler-to-bowler, and all-rounder-to-all-rounder comparisons.

## 📈 Visualizations

The project uses separate visualizations to explore batting and bowling performance, including:

- Run distributions
- Mean vs. median comparisons
- Strike-rate distributions
- Boundary-scoring patterns
- Bowling performance distributions
- Consistency comparisons

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming |
| Pandas | Data manipulation |
| NumPy | Numerical computing |
| Matplotlib | Data visualization |
| Seaborn | Statistical visualization |
| SciPy | Statistical testing |
| Google Colab | Development environment |

## 📁 Repository Structure

```text
IPL_PLAYER_SCOUTING/
│
├── data/
│   └── README.md
│
├── notebooks/
│   ├── 01_dataset_exploration.ipynb
│   └── IPL_Player_Analytics_FINAL.ipynb
│
├── .gitignore
└── README.md
```

## 🚀 Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/rsparikh157/IPL_PLAYER_SCOUTING.git
cd IPL_PLAYER_SCOUTING
```

### 2. Open the notebook

Open `notebooks/IPL_Player_Analytics_FINAL.ipynb` using Google Colab or Jupyter Notebook.

### 3. Prepare the datasets

Download the required IPL ball-by-ball data from [Cricsheet](https://cricsheet.org/), process it using the project's data preparation workflow, and place the five processed CSV files in the expected Google Drive directory.

### 4. Run the notebook

Execute the notebook cells in order, ensuring the dataset paths are configured correctly.

## 🔍 Key Analytical Considerations

- Player comparisons account for differences in playing roles.
- Unclassified players are retained rather than forced into a role.
- Undefined statistical rates are handled as unavailable values.
- Statistical significance is interpreted alongside practical performance differences.
- Innings-level statistical tests have limitations because repeated innings from the same player and match are not fully independent.

## 🔮 Future Improvements

- Build a web-based dashboard for player scouting.
- Add season-wise and venue-wise performance comparisons.
- Introduce opponent-specific performance analysis.
- Explore predictive models for player performance.
- Develop advanced player ranking and scouting metrics.

## 👨‍💻 Author

**Rutv Parikh**

B.Tech Computer Science Student

[GitHub Profile](https://github.com/rsparikh157)

---

*This project is developed for educational, analytical, and portfolio purposes. IPL data is used for statistical exploration and performance analysis.*
