import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import seaborn as sns
from pathlib import Path

CLEAN_DIR = Path(__file__).parent.parent / "data" / "clean"
OUT_DIR = Path(__file__).parent.parent / "outputs"

FOCUS_COUNTRIES = ["France", "United States", "Brazil", "India", "Nigeria", "Australia"]
SOURCE = "Source: Our World in Data (IHME, Global Burden of Disease)"

sns.set_theme(style="white", palette="husl")
HUSL = sns.color_palette("husl", 15)


def load() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    prev = pd.read_csv(CLEAN_DIR / "share-with-mental-or-substance-disorders.csv")
    burden = pd.read_csv(CLEAN_DIR / "burden-disease-from-mental-illness.csv")
    merged = prev.merge(burden, on=["country", "code", "year"])
    return prev, burden, merged


def add_source(ax: plt.Axes) -> None:
    ax.figure.text(0.01, 0.01, SOURCE, fontsize=8, color="grey", style="italic")


# ── 1. Bar chart horizontal — Top 15 prévalence moyenne ──────────
def plot_top15(prev: pd.DataFrame) -> None:
    top = (
        prev.groupby("country")["prevalence_pct"]
        .mean()
        .sort_values()
        .tail(15)
    )

    fig, ax = plt.subplots(figsize=(12, 7))
    fig.patch.set_facecolor("white")

    colors = sns.color_palette("husl", len(top))
    bars = ax.barh(top.index, top.values, color=colors)

    for bar, val in zip(bars, top.values):
        ax.text(val + 0.05, bar.get_y() + bar.get_height() / 2,
                f"{val:.2f}%", va="center", fontsize=9)

    ax.set_xlabel("Average Prevalence (%)", fontsize=11)
    ax.set_title("Top 15 Countries by Average Mental Health Disorder Prevalence (1990–2019)",
                 fontsize=13, fontweight="bold", pad=15)
    ax.set_xlim(0, top.max() * 1.12)
    ax.spines[["top", "right"]].set_visible(False)
    add_source(ax)

    plt.tight_layout(rect=[0, 0.03, 1, 1])
    fig.savefig(OUT_DIR / "01_top15_prevalence.png", dpi=150)
    plt.close()
    print("✓ 01_top15_prevalence.png")


# ── 2. Line chart — évolution 6 pays ─────────────────────────────
def plot_evolution(prev: pd.DataFrame) -> None:
    sub = prev[prev["country"].isin(FOCUS_COUNTRIES)]
    palette = dict(zip(FOCUS_COUNTRIES, sns.color_palette("husl", len(FOCUS_COUNTRIES))))

    fig, ax = plt.subplots(figsize=(12, 7))
    fig.patch.set_facecolor("white")

    for country, grp in sub.groupby("country"):
        grp = grp.sort_values("year")
        ax.plot(grp["year"], grp["prevalence_pct"],
                label=country, color=palette[country], linewidth=2.2, marker="o", markersize=3)

    ax.set_xlabel("Year", fontsize=11)
    ax.set_ylabel("Prevalence (%)", fontsize=11)
    ax.set_title("Mental Health Disorder Prevalence (1990–2019) — Selected Countries",
                 fontsize=13, fontweight="bold", pad=15)
    ax.legend(title="Country", frameon=False, fontsize=10)
    ax.spines[["top", "right"]].set_visible(False)
    add_source(ax)

    plt.tight_layout(rect=[0, 0.03, 1, 1])
    fig.savefig(OUT_DIR / "02_evolution_countries.png", dpi=150)
    plt.close()
    print("✓ 02_evolution_countries.png")


# ── 3. Scatter plot — prévalence vs DALYs (2019) ─────────────────
def plot_scatter(merged: pd.DataFrame) -> None:
    df_2019 = merged[merged["year"] == 2019].copy()

    fig, ax = plt.subplots(figsize=(12, 7))
    fig.patch.set_facecolor("white")

    ax.scatter(df_2019["prevalence_pct"], df_2019["dalys_share_pct"],
               alpha=0.55, edgecolors="white", linewidth=0.4,
               color=sns.color_palette("husl", 1)[0], s=60)

    # Identify outliers: top 5 by distance from the mean
    df_2019["dist"] = (
        ((df_2019["prevalence_pct"] - df_2019["prevalence_pct"].mean()) / df_2019["prevalence_pct"].std()) ** 2
        + ((df_2019["dalys_share_pct"] - df_2019["dalys_share_pct"].mean()) / df_2019["dalys_share_pct"].std()) ** 2
    ) ** 0.5
    outliers = df_2019.nlargest(5, "dist")

    for _, row in outliers.iterrows():
        ax.scatter(row["prevalence_pct"], row["dalys_share_pct"],
                   color="crimson", s=80, zorder=5)
        ax.annotate(row["country"],
                    xy=(row["prevalence_pct"], row["dalys_share_pct"]),
                    xytext=(6, 4), textcoords="offset points",
                    fontsize=8.5, color="crimson")

    # Trend line
    m, b = pd.Series(df_2019["prevalence_pct"]).pipe(
        lambda x: (
            (df_2019["dalys_share_pct"].cov(x) / x.var()),
            df_2019["dalys_share_pct"].mean() - (df_2019["dalys_share_pct"].cov(x) / x.var()) * x.mean()
        )
    )
    x_line = pd.Series([df_2019["prevalence_pct"].min(), df_2019["prevalence_pct"].max()])
    ax.plot(x_line, m * x_line + b, color="grey", linewidth=1.2, linestyle="--", label="Trend")

    r = df_2019["prevalence_pct"].corr(df_2019["dalys_share_pct"])
    ax.set_xlabel("Prevalence — mental disorders (% of population)", fontsize=11)
    ax.set_ylabel("DALYs share from mental disorders (%)", fontsize=11)
    ax.set_title(f"Prevalence vs. Disease Burden (DALYs) in 2019  |  r = {r:.2f}",
                 fontsize=13, fontweight="bold", pad=15)
    ax.spines[["top", "right"]].set_visible(False)
    add_source(ax)

    plt.tight_layout(rect=[0, 0.03, 1, 1])
    fig.savefig(OUT_DIR / "03_scatter_prevalence_dalys.png", dpi=150)
    plt.close()
    print("✓ 03_scatter_prevalence_dalys.png")


# ── 4. Heatmap — Top 30 pays × décennie ──────────────────────────
def plot_heatmap(prev: pd.DataFrame) -> None:
    def decade(y):
        if y <= 1999:
            return "1990s"
        elif y <= 2009:
            return "2000s"
        return "2010s"

    df = prev.copy()
    df["decade"] = df["year"].apply(decade)

    top30 = (
        prev.groupby("country")["prevalence_pct"]
        .mean()
        .sort_values(ascending=False)
        .head(30)
        .index.tolist()
    )

    pivot = (
        df[df["country"].isin(top30)]
        .groupby(["country", "decade"])["prevalence_pct"]
        .mean()
        .unstack("decade")[["1990s", "2000s", "2010s"]]
        .reindex(top30)
    )

    fig, ax = plt.subplots(figsize=(12, 9))
    fig.patch.set_facecolor("white")

    sns.heatmap(
        pivot, ax=ax, annot=True, fmt=".1f",
        cmap="YlOrRd", linewidths=0.4, linecolor="white",
        cbar_kws={"label": "Avg. Prevalence (%)"},
    )

    ax.set_title("Average Mental Health Disorder Prevalence — Top 30 Countries by Decade",
                 fontsize=13, fontweight="bold", pad=15)
    ax.set_xlabel("Decade", fontsize=11)
    ax.set_ylabel("Country", fontsize=11)
    ax.tick_params(axis="y", labelsize=9)
    add_source(ax)

    plt.tight_layout(rect=[0, 0.03, 1, 1])
    fig.savefig(OUT_DIR / "04_heatmap_decades.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("✓ 04_heatmap_decades.png")


if __name__ == "__main__":
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    prev, burden, merged = load()
    plot_top15(prev)
    plot_evolution(prev)
    plot_scatter(merged)
    plot_heatmap(prev)
    print(f"\n4 graphiques sauvegardés dans {OUT_DIR}/")
