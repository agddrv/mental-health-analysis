import requests
import pandas as pd
from pathlib import Path

RAW_DIR = Path(__file__).parent.parent / "data" / "raw"

# OWID chart slugs have changed since the original URLs were published.
# These are the current equivalent datasets, fetched via the public OWID API.
DATASETS = [
    {
        "indicator_id": 1188194,
        "filename": "share-with-mental-or-substance-disorders.csv",
        "description": "Current cases of mental disorders per 100 people",
    },
    {
        "indicator_id": 1160129,
        "filename": "burden-disease-from-mental-illness.csv",
        "description": "Share of total DALYs from mental disorders",
    },
]

BASE_URL = "https://api.ourworldindata.org/v1/indicators"


def fetch_indicator(indicator_id: int) -> pd.DataFrame:
    meta = requests.get(f"{BASE_URL}/{indicator_id}.metadata.json", timeout=30)
    meta.raise_for_status()
    metadata = meta.json()

    entity_map = {
        e["id"]: {"name": e["name"], "code": e.get("code", "")}
        for e in metadata["dimensions"]["entities"]["values"]
    }

    data = requests.get(f"{BASE_URL}/{indicator_id}.data.json", timeout=30)
    data.raise_for_status()
    payload = data.json()

    df = pd.DataFrame({
        "Entity": [entity_map[eid]["name"] for eid in payload["entities"]],
        "Code": [entity_map[eid]["code"] for eid in payload["entities"]],
        "Year": payload["years"],
        "Value": payload["values"],
    })
    return df


def download(dataset: dict) -> None:
    dest = RAW_DIR / dataset["filename"]
    df = fetch_indicator(dataset["indicator_id"])
    df.to_csv(dest, index=False)
    print(f"✓ {dataset['filename']} — {len(df)} lignes sauvegardées dans {dest}")


if __name__ == "__main__":
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for dataset in DATASETS:
        download(dataset)
