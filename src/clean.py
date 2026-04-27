import pandas as pd
from pathlib import Path

RAW_DIR = Path(__file__).parent.parent / "data" / "raw"
CLEAN_DIR = Path(__file__).parent.parent / "data" / "clean"

YEAR_MIN, YEAR_MAX = 1990, 2019

FILES = {
    "share-with-mental-or-substance-disorders.csv": {
        "rename": {"Entity": "country", "Code": "code", "Year": "year", "Value": "prevalence_pct"},
        "key_cols": ["country", "code", "year", "prevalence_pct"],
    },
    "burden-disease-from-mental-illness.csv": {
        "rename": {"Entity": "country", "Code": "code", "Year": "year", "Value": "dalys_share_pct"},
        "key_cols": ["country", "code", "year", "dalys_share_pct"],
    },
}

AGGREGATE_PREFIXES = ("OWID_", "WB_", "WHO_")


def is_real_country(code) -> bool:
    if pd.isna(code) or code == "":
        return False
    return not any(code.startswith(p) for p in AGGREGATE_PREFIXES)


def clean(filename: str, config: dict) -> None:
    df = pd.read_csv(RAW_DIR / filename)
    n_before = len(df)

    df = df.rename(columns=config["rename"])

    # Keep real countries only
    df = df[df["code"].apply(is_real_country)]

    # Drop nulls on key columns
    df = df.dropna(subset=config["key_cols"])

    # Filter years
    df = df[(df["year"] >= YEAR_MIN) & (df["year"] <= YEAR_MAX)]

    n_after = len(df)
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(CLEAN_DIR / filename, index=False)

    print(f"=== {filename} ===")
    print(f"  Lignes    : {n_before} → {n_after} ({n_before - n_after} supprimées)")
    print(f"  Colonnes  : {list(df.columns)}")
    print(f"  Années    : {df['year'].min()}–{df['year'].max()} ({df['year'].nunique()} années)")
    print(f"  Pays      : {df['country'].nunique()}")
    print()


if __name__ == "__main__":
    for filename, config in FILES.items():
        clean(filename, config)
