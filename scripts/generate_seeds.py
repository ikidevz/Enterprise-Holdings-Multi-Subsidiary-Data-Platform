import argparse
from pathlib import Path

import pandas as pd
import requests

PROJECT_ROOT = Path("/opt/airflow")
SEEDS_DIR = PROJECT_ROOT / "dbt" / "seeds"

FALLBACK_RATES = {
    "PHP": 1.0,
    "USD": 56.50,
    "EUR": 61.20,
    "JPY": 0.38,
    "SGD": 42.10,
}


def fetch_live_rates() -> dict:
    resp = requests.get(
        "https://api.frankfurter.app/latest",
        params={"from": "PHP"},
        timeout=10,
    )

    resp.raise_for_status()
    data = resp.json()
    rates = data["rates"]
    result = {"PHP": 1.0}

    for code in FALLBACK_RATES:
        if code == "PHP":
            continue
        if code in rates:
            result[code] = round(1 / rates[code], 4)
    return result


def write_rates(rates: dict):
    SEEDS_DIR.mkdir(parents=True, exist_ok=True)
    path = SEEDS_DIR / "fx_rates.csv"
    df = pd.DataFrame(list(rates.items()), columns=[
                      "currency_code", "php_equivalent"])
    df.to_csv(path, index=False)
    print(f"[OK] {path} written with {len(df)} currencies.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--fallback", action="store_true")
    args = parser.parse_args()

    if args.fallback:
        print("[INFO] Using static fallback FX rates.")
        write_rates(FALLBACK_RATES)
        return

    try:
        rates = fetch_live_rates()
    except Exception as exc:
        print(f"[WARNING] Live FX fetch failed: {exc}")
        print("[INFO] Using fallback FX rates.")
        rates = FALLBACK_RATES

    write_rates(rates)


if __name__ == "__main__":
    main()
