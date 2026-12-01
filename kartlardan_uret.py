"""Builds the golden set from the cards in one go.

data/kartlar.json  : student message + tool query for each card (K01–K40)
cevaplar.txt       : the assistant replies YOU wrote, one line per card ("K01: ...")

The script fills in the student message, runs the real konu_ara tool and adds your
reply, then writes data/altin.jsonl (kaynak = ai: AI-drafted replies, real student messages). Empty cards are skipped and listed.

    python kartlardan_uret.py
"""
import json
import re
import sys

from tools import ROOT, TOOLS, calistir

sys.stdout.reconfigure(encoding="utf-8")
SYSTEM = (ROOT / "data" / "system_prompt.txt").read_text(encoding="utf-8").strip()
kartlar = json.loads((ROOT / "data" / "kartlar.json").read_text(encoding="utf-8"))

# Assistant replies were drafted by an AI (Claude) and kept as is, so the label is ai.
# Student messages are real questions (public comments), recorded in kullanici_mesaji.
KAYNAK = "ai"

cevaplar = {}
for satir in (ROOT / "cevaplar.txt").read_text(encoding="utf-8-sig").splitlines():
    m = re.match(r"\s*(K\d\d)\s*:\s*(.*)", satir)
    if m and m.group(2).strip():
        cevaplar[m.group(1)] = m.group(2).strip().replace("\\n", "\n")

kayitlar, bos = [], []
for k in kartlar:
    cevap = cevaplar.get(k["id"])
    if not cevap:
        bos.append(k["id"])
        continue
    msgs = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": k["mesaj"]}]
    if k["sorgu"]:
        args = {"sorgu": k["sorgu"]}
        msgs.append({"role": "assistant", "tool_calls": [
            {"type": "function", "function": {"name": "konu_ara", "arguments": args}}]})
        msgs.append({"role": "tool", "name": "konu_ara", "content": calistir("konu_ara", args)})
    msgs.append({"role": "assistant", "content": cevap})
    kayitlar.append({"messages": msgs, "tools": TOOLS, "kaynak": KAYNAK, "kontrol": "-",
                     "kullanici_mesaji": "insan", "kart": k["id"]})

cikti = ROOT / "data" / "altin.jsonl"
with open(cikti, "w", encoding="utf-8") as f:
    for r in kayitlar:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")

print(f"{len(kayitlar)} sohbet yazıldı → {cikti.name}")
if bos:
    print(f"Boş kalan kartlar ({len(bos)}): {', '.join(bos)}")
kisa = [r["kart"] for r in kayitlar if len(r["messages"][-1]["content"].split()) < 12]
if kisa:
    print(f"Çok kısa cevaplar (12 kelimeden az), bir göz at: {', '.join(kisa)}")
