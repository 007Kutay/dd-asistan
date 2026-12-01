"""Final dataset + 90/10 split.

sohbetler.jsonl = 40 card chats (real student messages) + reviewed synthetic chats.
Test (~10%): 20 card chats (real student questions) + 10 human-reviewed synthetic chats
covering the other tools (soru_getir, cevap_kontrol, ivp_coz) and no-tool replies, because
the card chats only use konu_ara. Nothing in test is used for training.

    python bol.py
"""
import collections
import json
import random

from tools import ROOT

D = ROOT / "data"
kart = [json.loads(l) for l in open(D / "altin.jsonl", encoding="utf-8")]
sent = [json.loads(l) for l in open(D / "sentetik_kontrollu.jsonl", encoding="utf-8")]
rnd = random.Random(42)

test_kart = rnd.sample(kart, 20)
okunmus = collections.defaultdict(list)
for r in sent:
    if r["kontrol"] in ("ok", "duzeltildi") and r["senaryo"] != "konu":
        okunmus[r["senaryo"]].append(r)
plan = {"kontrol": 3, "ivp": 3, "soru": 2, "sohbet": 2}
test_sent = [x for s, k in plan.items() for x in rnd.sample(okunmus[s], min(k, len(okunmus[s])))]

test_ids = {id(x) for x in test_kart + test_sent}
hepsi = kart + sent
for r in hepsi:
    r["bolum"] = "test" if id(r) in test_ids else "train"

def yaz(ad, rows):
    with open(D / ad, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

yaz("sohbetler.jsonl", hepsi)
yaz("train.jsonl", [r for r in hepsi if r["bolum"] == "train"])
yaz("test.jsonl", [r for r in hepsi if r["bolum"] == "test"])
n_test = len(test_kart) + len(test_sent)
print(f"Toplam {len(hepsi)} · train {len(hepsi) - n_test} · test {n_test} (%{100 * n_test / len(hepsi):.0f})")
print(f"Test: {len(test_kart)} kart sohbeti + {len(test_sent)} incelenmiş sentetik {dict(collections.Counter(x['senaryo'] for x in test_sent))}")
