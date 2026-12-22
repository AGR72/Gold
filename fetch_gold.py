import json
import sys
from datetime import datetime, timezone

import pandas as pd
import yfinance as yf

# Or en dollars par once troy (contrat à terme GC=F), converti avec les taux de change
df = yf.download(["GC=F", "USDCHF=X", "EURUSD=X"], period="1y", interval="1d",
                 group_by="ticker", auto_adjust=False, progress=False)

d = pd.concat({
    "usd": df["GC=F"]["Close"],
    "usdchf": df["USDCHF=X"]["Close"],   # francs par dollar
    "eurusd": df["EURUSD=X"]["Close"],   # dollars par euro
}, axis=1).ffill().dropna()

if len(d) < 2:
    sys.exit("Aucune donnée récupérée, data.json conservé tel quel.")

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
