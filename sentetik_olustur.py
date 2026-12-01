"""Builds the synthetic chats (kaynak = ai) from scenario specs.

How the synthetic set was made
------------------------------
Model: Claude Opus 5.5 (Anthropic), in a chat session. The model was shown the 40
real student questions and their reference replies (data/altin.jsonl) as style examples
and asked to write new scenarios of the types the golden set lacks: practice questions,
answer checking, numeric IVP solving, missing information, greetings, off-topic requests
and homework refusals. For every scenario it wrote the student message(s), the tool call
arguments and the assistant reply. Replies may contain placeholders ({soru}, {y},
{cevap}) because the model does not know the tool output in advance: this script runs
the REAL tool and fills the value in. So every number in a tool message is computed,
never invented.

Specs live in spec/*.json. Output: data/sentetik.jsonl (kontrol = "-" until a human reads it).

    python sentetik_olustur.py
"""
import json
import random
import sys

from tools import ROOT, TOOLS, calistir, _db

sys.stdout.reconfigure(encoding="utf-8")
SYSTEM = (ROOT / "data" / "system_prompt.txt").read_text(encoding="utf-8").strip()


def fmt(v):
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return s.replace(".", ",")


def cagri(msgs, ad, args):
    msgs.append({"role": "assistant", "tool_calls": [
        {"type": "function", "function": {"name": ad, "arguments": args}}]})
    sonuc = calistir(ad, args)
    msgs.append({"role": "tool", "name": ad, "content": sonuc})
    return json.loads(sonuc)


def soru_sec(kategori, zorluk, seed):
    """soru_getir picks at random; we fix the pick with a seed so the build is reproducible."""
    rows = _db().execute("SELECT id, soru FROM sorular WHERE kategori=? AND zorluk=? ORDER BY id",
                         (kategori, zorluk)).fetchall()
    return random.Random(seed).choice(rows)


def soru_getir_cagri(msgs, kategori, zorluk, seed):
    args = {"kategori": kategori, "zorluk": zorluk}
    sid, soru = soru_sec(kategori, zorluk, seed)
    msgs.append({"role": "assistant", "tool_calls": [
        {"type": "function", "function": {"name": "soru_getir", "arguments": args}}]})
    msgs.append({"role": "tool", "name": "soru_getir",
                 "content": json.dumps({"soru_id": sid, "soru": soru}, ensure_ascii=False)})
    return sid, soru


def ogrenci_cevabi(sid, dogru, seed):
    key = _db().execute("SELECT dogru_cevap FROM sorular WHERE id=?", (sid,)).fetchone()[0]
    if dogru:
        return round(key, 4)
    r = random.Random(seed)
    adaylar = [key * f for f in (1.1, 0.9, 1.25, 0.8, 2, 0.5)] + ([-key] if key else []) + [key + 1, key - 2]
    adaylar = [a for a in adaylar if abs(a - key) > 0.01 * max(1, abs(key))]
    yanlis = r.choice(adaylar)
    return round(yanlis, 3)


def olustur(s, i):
    t = s["tip"]
    m = [{"role": "system", "content": SYSTEM}]
    if t in ("sohbet", "eksik"):
        for u, a in s["turlar"]:
            m += [{"role": "user", "content": u}, {"role": "assistant", "content": a}]
    elif t == "konu":
        m.append({"role": "user", "content": s["u"]})
        cagri(m, "konu_ara", {"sorgu": s["q"]})
        m.append({"role": "assistant", "content": s["a"]})
        if s.get("u2"):
            m.append({"role": "user", "content": s["u2"]})
            if s.get("k"):
                _, soru = soru_getir_cagri(m, s["k"], s["z"], s.get("seed", i))
                m.append({"role": "assistant", "content": s["a2"].replace("{soru}", soru)})
            else:
                m.append({"role": "assistant", "content": s["a2"]})
    elif t == "soru":
        m.append({"role": "user", "content": s["u"]})
        _, soru = soru_getir_cagri(m, s["k"], s["z"], s.get("seed", i))
        m.append({"role": "assistant", "content": s["a"].replace("{soru}", soru)})
    elif t == "kontrol":
        m.append({"role": "user", "content": s["u"]})
        sid, soru = soru_getir_cagri(m, s["k"], s["z"], s.get("seed", i))
        m.append({"role": "assistant", "content": s["a1"].replace("{soru}", soru)})
        cevap = ogrenci_cevabi(sid, s["dogru"], i)
        m.append({"role": "user", "content": s["u2"].replace("{cevap}", fmt(cevap))})
        sonuc = cagri(m, "cevap_kontrol", {"soru_id": sid, "cevap": cevap})
        if sonuc["dogru_mu"] != s["dogru"]:
            raise ValueError(f"spec {i}: beklenen dogru={s['dogru']} ama araç {sonuc}")
        m.append({"role": "assistant", "content": s["a2"]})
    elif t in ("ivp", "ivp_hata"):
        m.append({"role": "user", "content": s["u"]})
        if s.get("on"):  # assistant asks for missing info first
            m.append({"role": "assistant", "content": s["on"][0]})
            m.append({"role": "user", "content": s["on"][1]})
        args = {"f": s["f"], "mertebe": s["m"], "x0": s["x0"], "y0": s["y0"], "x_hedef": s["xh"]}
        if "yp0" in s:
            args["yp0"] = s["yp0"]
        sonuc = cagri(m, "ivp_coz", args)
        if t == "ivp":
            if "y" not in sonuc:
                raise ValueError(f"spec {i}: ivp çözülemedi {sonuc}")
            m.append({"role": "assistant", "content": s["a"].replace("{y}", fmt(sonuc["y"]))})
        else:
            if "hata" not in sonuc:
                raise ValueError(f"spec {i}: hata bekleniyordu {sonuc}")
            m.append({"role": "assistant", "content": s["a"]})
    else:
        raise ValueError(f"bilinmeyen tip {t}")
    return {"messages": m, "tools": TOOLS, "kaynak": "ai", "kontrol": "-", "senaryo": t}


def main():
    specs = []
    for p in sorted((ROOT / "spec").glob("*.json")):
        specs += json.loads(p.read_text(encoding="utf-8"))
    kayitlar = [olustur(s, i) for i, s in enumerate(specs)]
    random.Random(42).shuffle(kayitlar)
    out = ROOT / "data" / "sentetik.jsonl"
    with open(out, "w", encoding="utf-8") as f:
        for i, r in enumerate(kayitlar, 1):
            r["id"] = f"S{i:03d}"
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    from collections import Counter
    print(f"{len(kayitlar)} sentetik sohbet → {out.name}")
    print(dict(Counter(r["senaryo"] for r in kayitlar)))


if __name__ == "__main__":
    main()
