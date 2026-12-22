import json
import sys
import time
from datetime import datetime, timezone

import pandas as pd
import yfinance as yf


def close(sym):
    """Télécharge les cours de clôture sur 1 an, un symbole à la fois (3 essais)."""
    for essai in range(3):
        try:
            s = yf.Ticker(sym).history(period="1y", interval="1d", auto_adjust=False)["Close"]
            if len(s) > 1:
                s.index = s.index.tz_localize(None).normalize()
                return s[~s.index.duplicated(keep="last")]
        except Exception as e:
            print(sym, "essai", essai + 1, "échec :", e)
        time.sleep(3)
    return None


# Or en dollars par once troy (contrat à terme GC=F), converti avec les taux de change
usd = close("GC=F")
usdchf = close("USDCHF=X")   # francs par dollar
eurusd = close("EURUSD=X")   # dollars par euro

if usd is None or usdchf is None or eurusd is None:
    sys.exit("Aucune donnée récupérée, data.json conservé tel quel.")

d = pd.concat({"usd": usd, "usdchf": usdchf, "eurusd": eurusd}, axis=1).ffill().dropna()
if len(d) < 2:
    sys.exit("Pas assez de données, data.json conservé tel quel.")

d["chf"] = d["usd"] * d["usdchf"]
d["eur"] = d["usd"] / d["eurusd"]

with open("data.json", "w", encoding="utf-8") as f:
    json.dump({
        "updated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "dates": [x.strftime("%Y-%m-%d") for x in d.index],
        "usd": [round(float(v), 2) for v in d["usd"]],
        "chf": [round(float(v), 2) for v in d["chf"]],
        "eur": [round(float(v), 2) for v in d["eur"]],
    }, f, separators=(",", ":"))
print(len(d), "jours enregistrés")
