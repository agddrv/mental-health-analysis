# 🧠 Mental Health Disorder Analysis (1990–2019)

![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-2.x-150458?logo=pandas&logoColor=white)
![seaborn](https://img.shields.io/badge/seaborn-0.13-4c72b0)
![Data](https://img.shields.io/badge/Data-Our%20World%20in%20Data-brightgreen)
![Status](https://img.shields.io/badge/status-complete-success)

A data analysis project exploring the global prevalence of mental health disorders and their associated disease burden across 204 countries over three decades (1990–2019).

---

## ❓ Central Analytical Question

> **How has the global prevalence of mental health disorders evolved between 1990 and 2019, and how does it relate to the overall burden of disease (DALYs)?**

---

## 🔍 Key Findings

- 🇳🇿 **New Zealand (17.84%)**, 🇮🇷 **Iran (17.55%)** and 🇵🇹 **Portugal (17.04%)** record the highest average prevalence rates over the period — all above the global mean by more than 5 percentage points.

- 📈 **Global prevalence is rising consistently** across all three decades:
  `11.3%` (1990s) → `11.7%` (2000s) → `12.2%` (2010s), suggesting a structural upward trend rather than a transient spike.

- 🔗 **Moderate positive correlation (r = 0.67)** between prevalence and share of DALYs — the two indicators move together but diverge enough to measure distinct dimensions of mental health burden.

- 🇦🇺 **Australia shows the steepest increase** among monitored countries, rising **+3.4 percentage points** between the 1990s and 2010s (15.2% → 18.6%), the largest progression among the six focus countries.

---

## 📊 Visualisations

| # | File | Description |
|---|------|-------------|
| 1 | `outputs/01_top15_prevalence.png` | Horizontal bar chart — Top 15 countries by average prevalence (1990–2019), gradient colours |
| 2 | `outputs/02_evolution_countries.png` | Line chart — Prevalence trend for France, USA, Brazil, India, Nigeria, Australia |
| 3 | `outputs/03_scatter_prevalence_dalys.png` | Scatter plot — Prevalence vs. DALYs share in 2019, with 5 annotated outliers and trend line |
| 4 | `outputs/04_heatmap_decades.png` | Heatmap — Average prevalence for the Top 30 countries across three decades |

---

## 🗂️ Project Structure

```
mental-health-analysis/
├── data/
│   ├── raw/          # Downloaded from Our World in Data API
│   └── clean/        # Filtered (real countries, 1990–2019, no nulls)
├── src/
│   ├── ingest.py     # Downloads raw data from OWID API
│   ├── clean.py      # Cleans and filters the datasets
│   ├── analyze.py    # Computes statistics and prints results
│   └── visualize.py  # Generates the 4 output charts
├── outputs/          # Saved PNG figures
├── notebooks/        # (reserved for exploratory notebooks)
├── requirements.txt
└── README.md
```

---

## 🗃️ Data Sources

| Dataset | Source | Indicator |
|---------|--------|-----------|
| Mental disorder prevalence | [Our World in Data](https://ourworldindata.org) / IHME — Global Burden of Disease | Cases per 100 people |
| Disease burden (DALYs) | [Our World in Data](https://ourworldindata.org) / IHME — Global Burden of Disease | Share of total DALYs from mental disorders (%) |

Data covers **204 countries**, years **1990–2019**.

---

## 🛠️ Stack

| Tool | Role |
|------|------|
| `Python 3.11` | Core language |
| `pandas` | Data loading, cleaning, aggregation |
| `matplotlib` | Chart rendering |
| `seaborn` | Styling and heatmap |
| `requests` | HTTP downloads from OWID API |
| `openpyxl` | Excel export support |

---

## ▶️ How to Reproduce

**1. Install dependencies**
```bash
pip install -r requirements.txt
```

**2. Download raw data**
```bash
python src/ingest.py
```

**3. Clean and filter**
```bash
python src/clean.py
```

**4. Run analysis (terminal output)**
```bash
python src/analyze.py
```

**5. Generate visualisations**
```bash
python src/visualize.py
```

Charts are saved to `outputs/`.

---

## 📋 Analysis Report (Terminal Output)

Running `src/analyze.py` prints four sections directly in the terminal:
- **Top 15 countries** ranked by average prevalence
- **Decade-by-decade evolution** for 6 selected countries
- **Pearson correlation** between prevalence and DALYs
- **Descriptive statistics** (mean, min, max, std) per decade for both indicators

---

*Data retrieved via the [Our World in Data public API](https://api.ourworldindata.org). All figures reflect age-standardised estimates from the IHME Global Burden of Disease study.*
