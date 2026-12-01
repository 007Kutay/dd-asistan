"""Builds dd.db: topic notes (data/konular.json) + practice question bank (data/soru_bankasi.csv).

The question bank is the public 50-question demo set from NEXA-Bench (sorular/007Kutay.csv).
The 153-question hidden Week 4 benchmark is NOT used here, so fine-tuning cannot leak it.
"""
import csv
import json
import sqlite3

from tools import DB, ROOT

DB.unlink(missing_ok=True)
con = sqlite3.connect(DB)
con.execute("CREATE TABLE konular (id TEXT PRIMARY KEY, baslik TEXT, anahtar TEXT, ozet TEXT, formul TEXT)")
con.execute("CREATE TABLE sorular (id TEXT PRIMARY KEY, kategori TEXT, zorluk INTEGER, soru TEXT,"
            " dogru_cevap REAL, tolerans REAL)")

konular = json.loads((ROOT / "data" / "konular.json").read_text(encoding="utf-8"))
con.executemany("INSERT INTO konular VALUES (?,?,?,?,?)",
                [(k["id"], k["baslik"], k["anahtar"], k["ozet"], k["formul"]) for k in konular])

with open(ROOT / "data" / "soru_bankasi.csv", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
con.executemany("INSERT INTO sorular VALUES (?,?,?,?,?,?)", [
    (r["id"], r["kategori"], int(r["zorluk"]), r["soru"], float(r["dogru_cevap"]),
     float(r["tolerans"].rstrip("%")) / 100) for r in rows])
con.commit()
print(f"dd.db hazır: {len(konular)} konu, {len(rows)} soru")
