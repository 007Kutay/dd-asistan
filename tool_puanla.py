"""Fair re-scoring of the Colab tool-call test (Task 3).

The notebook compares arguments as plain strings, which is too strict:
  - ivp_coz: "8*x - 4*y" and "-4*y + 8*x" are the same function → compared with SymPy
  - konu_ara: the query is free text → correct if it finds the same top note as the expected query

    python tool_puanla.py tool_testi_detay_dd-asistan-qwen3-4b.json qwen3-4b
"""
import json
import re
import sys
from collections import defaultdict

import sympy as sp

from tools import ROOT, konu_ara

sys.stdout.reconfigure(encoding="utf-8")
detay = json.load(open(sys.argv[1], encoding="utf-8"))
ad = sys.argv[2] if len(sys.argv) > 2 else "model"
test = [json.loads(l) for l in open(ROOT / "data" / "test.jsonl", encoding="utf-8")]


def beklenen(k):
    m = k["messages"]
    i = next(j for j, x in enumerate(m) if x["role"] == "user")
    return m[i + 1]["tool_calls"][0]["function"] if m[i + 1].get("tool_calls") else None


def cagri(cikti):
    for blok in re.findall(r"\{.*\}", cikti, flags=re.S):
        try:
            j = json.loads(blok)
        except json.JSONDecodeError:
            continue
        if isinstance(j, dict) and "name" in j:
            j["arguments"] = j.get("arguments", j.get("parameters", {}))
            return j
    return "bozuk" if ("<tool_call>" in cikti or '"name"' in cikti) else None


def ust(q):
    r = konu_ara(q)
    return r["sonuclar"][0]["baslik"] if r.get("sonuclar") else None


def arg_dogru(p, b):
    pa, ba = p["arguments"], b["arguments"]
    if b["name"] == "konu_ara":
        return ust(str(pa.get("sorgu", ""))) == ust(ba["sorgu"])
    if set(pa) != set(ba):
        return False
    for k, v in ba.items():
        try:
            if k == "f":
                if sp.simplify(sp.sympify(str(pa[k]).replace("^", "**")) - sp.sympify(v)) != 0:
                    return False
            elif isinstance(v, (int, float)):
                if abs(float(pa[k]) - float(v)) > 1e-6:
                    return False
            elif str(pa[k]) != str(v):
                return False
        except Exception:
            return False
    return True


satirlar = [f"# Tool-call testi · {ad}", "",
            "30 test sohbeti, ilk asistan adımı. Argümanlar adil karşılaştırıldı (SymPy, konu_ara için aynı nota ulaşma).", "",
            "| Aşama | Doğru tool | Doğru argüman | Gereksiz tool (araçsız sohbetlerde) | Format hatası |",
            "|---|---|---|---|---|"]
tool_bazli = []
for faz, etiket in (("once", "Taban"), ("sonra", "Fine-tune")):
    n = ad_ok = arg_ok = ts = gereksiz = fmt = 0
    per = defaultdict(lambda: [0, 0, 0])
    for k, s in zip(test, detay[faz]):
        b, p = beklenen(k), cagri(s["cikti"])
        if p == "bozuk":
            fmt, p = fmt + 1, None
        if b:
            n += 1
            per[b["name"]][0] += 1
            if p and p["name"] == b["name"]:
                ad_ok += 1
                per[b["name"]][1] += 1
                if arg_dogru(p, b):
                    arg_ok += 1
                    per[b["name"]][2] += 1
        else:
            ts += 1
            gereksiz += p is not None
    satirlar.append(f"| {etiket} | {ad_ok}/{n} | {arg_ok}/{n} | {gereksiz}/{ts} | {fmt} |")
    tool_bazli.append((etiket, dict(per)))
satirlar += ["", "## Tool bazında (doğru tool / doğru argüman / toplam)", ""]
for etiket, per in tool_bazli:
    satirlar.append(f"- {etiket}: " + ", ".join(f"{t} {v[1]}/{v[2]}/{v[0]}" for t, v in per.items()))
print("\n".join(satirlar))
(ROOT / "rapor").mkdir(exist_ok=True)
(ROOT / "rapor" / f"tool_testi_{ad}.md").write_text("\n".join(satirlar) + "\n", encoding="utf-8")
