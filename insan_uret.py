"""Hand-written golden set (kaynak = insan) from insan_sohbet.txt.

Write each chat as a block in insan_sohbet.txt:

    ## S01
    öğrenci: integral çarpanı nasıl bulunuyordu
    araç: konu_ara | sorgu=integral çarpanı
    asistan: önce denklemi y' + p(x)y = q(x) yap, sonra ...

    ## S02
    öğrenci: selam
    araç: yok
    asistan: selam! hangi konuya bakıyoruz?

Tool lines:
    araç: konu_ara | sorgu=...
    araç: soru_getir | kategori=birinci_mertebe | zorluk=2
    araç: ivp_coz | f=-2*y + x | mertebe=1 | x0=0 | y0=1 | x_hedef=1        (2. mertebe: yp0=...)
    araç: cevap_kontrol | soru_id=007-012 | cevap=2.35
    araç: yok

    python insan_uret.py sonuc   # shows the real tool result for every block, so you can write the reply
    python insan_uret.py         # → data/altin_insan.jsonl
"""
import json
import re
import sys

from tools import ROOT, TOOLS, calistir

sys.stdout.reconfigure(encoding="utf-8")
SYSTEM = (ROOT / "data" / "system_prompt.txt").read_text(encoding="utf-8").strip()
METIN = ROOT / "insan_sohbet.txt"
SAYI = {"zorluk", "mertebe", "x0", "y0", "yp0", "x_hedef", "cevap"}


def bloklar():
    for parca in re.split(r"^##\s*", METIN.read_text(encoding="utf-8-sig"), flags=re.M)[1:]:
        satirlar = parca.strip().splitlines()
        kid, alan = satirlar[0].strip(), {}
        for s in satirlar[1:]:
            if ":" in s and not s.lstrip().startswith("#"):
                k, v = s.split(":", 1)
                alan[k.strip().lower()] = v.strip()
        yield kid, alan


def arac(satir):
    if not satir or satir.lower() == "yok":
        return None, None
    ad, *parcalar = [p.strip() for p in satir.split("|")]
    args = {}
    for p in parcalar:
        k, v = [x.strip() for x in p.split("=", 1)]
        if k in SAYI:
            v = float(v.replace(",", "."))
            v = int(v) if v.is_integer() and k in ("zorluk", "mertebe") else v
        args[k] = v
    return ad, args


def main():
    sonuc_modu = len(sys.argv) > 1 and sys.argv[1] == "sonuc"
    kayitlar, eksik = [], []
    for kid, a in bloklar():
        ad, args = arac(a.get("araç") or a.get("arac"))
        sonuc = calistir(ad, args) if ad else None
        if sonuc_modu:
            print(f"{kid}: {a.get('öğrenci', '')[:60]}\n   → {sonuc or '(araç yok)'}\n")
            continue
        if not a.get("öğrenci") or not a.get("asistan"):
            eksik.append(kid)
            continue
        m = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": a["öğrenci"]}]
        if ad:
            m.append({"role": "assistant", "tool_calls": [{"type": "function", "function": {"name": ad, "arguments": args}}]})
            m.append({"role": "tool", "name": ad, "content": sonuc})
        m.append({"role": "assistant", "content": a["asistan"]})
        kayitlar.append({"messages": m, "tools": TOOLS, "kaynak": "insan", "kontrol": "ok", "id": f"H-{kid}"})
    if sonuc_modu:
        return
    with open(ROOT / "data" / "altin_insan.jsonl", "w", encoding="utf-8") as f:
        for r in kayitlar:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"{len(kayitlar)} elle yazılmış sohbet → data/altin_insan.jsonl")
    if eksik:
        print("Öğrenci ya da asistan satırı eksik:", ", ".join(eksik))


if __name__ == "__main__":
    main()
