"""Human review of the synthetic set (Task 1 · at least 20% / 50 chats read by hand).

    python inceleme.py hazirla      # picks 60 chats (all scenario types) → inceleme.txt
    (open inceleme.txt, read each chat, write ok / duzeltildi / sil on its label line)
    python inceleme.py uygula       # applies labels → data/sentetik_kontrollu.jsonl + rapor

Label line examples:
    S014 | ok
    S027 | sil | asistan sayıyı yanlış yorumlamış
    S031 | duzeltildi | <the corrected final assistant reply, one line>
"""
import collections
import json
import random
import sys

from tools import ROOT

sys.stdout.reconfigure(encoding="utf-8")
GIRDI = ROOT / "data" / "sentetik.jsonl"
DOSYA = ROOT / "inceleme.txt"
CIKTI = ROOT / "data" / "sentetik_kontrollu.jsonl"


def oku():
    return [json.loads(l) for l in open(GIRDI, encoding="utf-8") if l.strip()]


def hazirla(n=60):
    kayit = oku()
    gruplar = collections.defaultdict(list)
    for r in kayit:
        gruplar[r["senaryo"]].append(r)
    rnd = random.Random(7)
    secim = []
    for g in gruplar.values():  # proportional, at least 3 per type
        k = max(3, round(n * len(g) / len(kayit)))
        secim += rnd.sample(g, min(k, len(g)))
    secim.sort(key=lambda r: r["id"])
    L = ["# Sentetik inceleme · her sohbeti oku, en alttaki etiket satırını doldur.",
         "# ok = sorun yok · duzeltildi = son asistan cevabını düzelttim (yeni cevabı yaz) · sil = veriden çıkar",
         "# Kontrol et: araç doğru mu seçilmiş, argümanlar doğru mu, cevap araç sonucuyla tutarlı mı, Türkçe doğal mı.", ""]
    for r in secim:
        L.append("=" * 70)
        L.append(f"{r['id']} · {r['senaryo']}")
        for m in r["messages"][1:]:
            if m.get("tool_calls"):
                fn = m["tool_calls"][0]["function"]
                L.append(f"  [ARAÇ ÇAĞRISI] {fn['name']} {json.dumps(fn['arguments'], ensure_ascii=False)}")
            elif m["role"] == "tool":
                L.append(f"  [ARAÇ SONUCU] {m['content'][:300]}")
            else:
                L.append(f"  {'ÖĞRENCİ' if m['role'] == 'user' else 'ASİSTAN'}: {m['content']}")
        L.append(f"{r['id']} | ")
        L.append("")
    DOSYA.write_text("\n".join(L), encoding="utf-8-sig")
    print(f"{len(secim)} sohbet → {DOSYA.name}. Her etiket satırına ok / duzeltildi / sil yaz.")


def uygula():
    etiket = {}
    for l in DOSYA.read_text(encoding="utf-8-sig").splitlines():
        p = [x.strip() for x in l.split("|", 2)]
        if len(p) >= 2 and p[0].startswith("S") and p[1] in ("ok", "duzeltildi", "sil"):
            etiket[p[0]] = (p[1], p[2] if len(p) > 2 else "")
    bos = [l.split("|")[0].strip() for l in DOSYA.read_text(encoding="utf-8-sig").splitlines()
           if l.startswith("S") and "|" in l and not l.split("|", 2)[1].strip()]
    if bos:
        sys.exit(f"Etiketi boş {len(bos)} sohbet var: {', '.join(bos[:10])}… Önce hepsini doldur.")
    kayit, sayac, notlar = oku(), collections.Counter(), []
    with open(CIKTI, "w", encoding="utf-8") as f:
        for r in kayit:
            if r["id"] in etiket:
                e, ek = etiket[r["id"]]
                sayac[e] += 1
                if e == "sil":
                    notlar.append(f"{r['id']} silindi: {ek}")
                    continue
                if e == "duzeltildi":
                    if not ek:
                        sys.exit(f"{r['id']}: duzeltildi ama yeni cevap yazılmamış")
                    r["messages"][-1]["content"] = ek
                    notlar.append(f"{r['id']} düzeltildi")
                r["kontrol"] = e
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    okunan = sum(sayac.values())
    rapor = [f"# Sentetik inceleme raporu", "",
             f"- Toplam sentetik: {len(kayit)} · elle okunan: **{okunan}** (%{100 * okunan / len(kayit):.0f})",
             f"- ok {sayac['ok']} · duzeltildi {sayac['duzeltildi']} · sil {sayac['sil']}",
             f"- Kalan sentetik: {len(kayit) - sayac['sil']}", ""] + [f"- {n}" for n in notlar]
    (ROOT / "rapor").mkdir(exist_ok=True)
    (ROOT / "rapor" / "inceleme.md").write_text("\n".join(rapor) + "\n", encoding="utf-8")
    print("\n".join(rapor))


if __name__ == "__main__":
    {"hazirla": hazirla, "uygula": uygula}[sys.argv[1] if len(sys.argv) > 1 else "hazirla"]()
