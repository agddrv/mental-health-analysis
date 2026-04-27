import pandas as pd
from pathlib import Path

CLEAN_DIR = Path(__file__).parent.parent / "data" / "clean"

FOCUS_COUNTRIES = ["France", "United States", "Brazil", "India", "Nigeria", "Australia"]

DECADES = {"1990s": (1990, 1999), "2000s": (2000, 2009), "2010s": (2010, 2019)}


def load() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    prev = pd.read_csv(CLEAN_DIR / "share-with-mental-or-substance-disorders.csv")
    burden = pd.read_csv(CLEAN_DIR / "burden-disease-from-mental-illness.csv")
    merged = prev.merge(burden, on=["country", "code", "year"])
    return prev, burden, merged


def section(title: str) -> None:
    print(f"\n{'═' * 60}")
    print(f"  {title}")
    print(f"{'═' * 60}")


# ── 1. Top 15 pays par prévalence moyenne ────────────────────────
def top15_prevalence(prev: pd.DataFrame) -> None:
    section("1. Top 15 — Prévalence moyenne (1990–2019)")
    top = (
        prev.groupby("country")["prevalence_pct"]
        .mean()
        .sort_values(ascending=False)
        .head(15)
        .reset_index()
    )
    top.index += 1
    top.columns = ["Pays", "Prévalence moy. (%)"]
    top["Prévalence moy. (%)"] = top["Prévalence moy. (%)"].round(2)
    print(top.to_string(index=True))


# ── 2. Évolution temporelle — 6 pays ────────────────────────────
def temporal_evolution(prev: pd.DataFrame) -> None:
    section("2. Évolution de la prévalence (%) — 6 pays sélectionnés")
    sub = prev[prev["country"].isin(FOCUS_COUNTRIES)].copy()
    sub["decade"] = (sub["year"] // 10 * 10).astype(str) + "s"

    pivot = (
        sub.groupby(["country", "decade"])["prevalence_pct"]
        .mean()
        .round(2)
        .unstack("decade")
    )
    # Add overall mean
    pivot["Moy. globale"] = sub.groupby("country")["prevalence_pct"].mean().round(2)
    print(pivot.to_string())


# ── 3. Corrélation prévalence / DALYs ────────────────────────────
def correlation(merged: pd.DataFrame) -> None:
    section("3. Corrélation — prevalence_pct × dalys_share_pct")
    r = merged[["prevalence_pct", "dalys_share_pct"]].corr()
    print(r.round(4).to_string())
    val = merged["prevalence_pct"].corr(merged["dalys_share_pct"])
    strength = "forte" if abs(val) > 0.7 else "modérée" if abs(val) > 0.4 else "faible"
    direction = "positive" if val > 0 else "négative"
    print(f"\n  → r = {val:.4f}  |  corrélation {strength} {direction}")


# ── 4. Statistiques descriptives par décennie ────────────────────
def stats_by_decade(prev: pd.DataFrame, burden: pd.DataFrame) -> None:
    section("4. Statistiques descriptives par décennie")

    rows = []
    for decade, (y_min, y_max) in DECADES.items():
        p = prev[(prev["year"] >= y_min) & (prev["year"] <= y_max)]["prevalence_pct"]
        b = burden[(burden["year"] >= y_min) & (burden["year"] <= y_max)]["dalys_share_pct"]
        rows.append({
            "Décennie": decade,
            "Prévalence moy.": round(p.mean(), 3),
            "Prévalence min.": round(p.min(), 3),
            "Prévalence max.": round(p.max(), 3),
            "Prévalence std.": round(p.std(), 3),
            "DALYs moy. (%)": round(b.mean(), 3),
            "DALYs min. (%)": round(b.min(), 3),
            "DALYs max. (%)": round(b.max(), 3),
            "DALYs std. (%)": round(b.std(), 3),
        })

    df = pd.DataFrame(rows).set_index("Décennie")
    print(df.to_string())


if __name__ == "__main__":
    prev, burden, merged = load()
    top15_prevalence(prev)
    temporal_evolution(prev)
    correlation(merged)
    stats_by_decade(prev, burden)
    print(f"\n{'═' * 60}\n")
