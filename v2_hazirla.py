"""v2 data: adds new chats to the v1 training set; the test set stays the same.

New specs: 6_aracsiz (89 no-tool chats), 7_takip (20 chats: tool, then a follow-up answered
WITHOUT a tool), 8_uzun (20 step-by-step solutions, checked against ivp_coz).
Goal: lower the tool ratio (over-calling) and keep long reasoning (Week 4 math drop).

    python v2_hazirla.py     # → data/train_v2.jsonl
"""
import collections
import json

from sentetik_olustur import olustur
from tools import ROOT

D = ROOT / "data"
specs = []
for ad in ("6_aracsiz.json", "7_takip.json", "8_uzun.json"):
    for s in json.loads((ROOT / "spec" / ad).read_text(encoding="utf-8")):
        s["_dosya"] = ad
        specs.append(s)
ek = []
for i, s in enumerate(specs):
    r = olustur(s, 1000 + i)
    r["id"], r["surum"] = f"V2-{i + 1:03d}", "v2"
    ek.append(r)
with open(D / "sentetik_v2_ek.jsonl", "w", encoding="utf-8") as f:
    for r in ek:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")

train = [json.loads(l) for l in open(D / "train.jsonl", encoding="utf-8")]
v2 = train + ek
with open(D / "train_v2.jsonl", "w", encoding="utf-8") as f:
    for r in v2:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")

def oran(rows):
    t = sum(any(m.get("tool_calls") for m in r["messages"]) for r in rows)
    return f"{t}/{len(rows)} (%{100 * t / len(rows):.0f})"

def ort_uzunluk(rows):
    n = [len(m["content"].split()) for r in rows for m in r["messages"] if m["role"] == "assistant" and m.get("content")]
    return sum(n) / len(n)

print("Yeni sohbet:", len(ek), dict(collections.Counter(r["senaryo"] for r in ek)))
print("Train v1:", len(train), "tool oranı", oran(train), f"· ort. asistan cevabı {ort_uzunluk(train):.0f} kelime")
print("Train v2:", len(v2), "tool oranı", oran(v2), f"· ort. asistan cevabı {ort_uzunluk(v2):.0f} kelime")
