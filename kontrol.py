"""Script check for sohbetler.jsonl (Task 1 · mandatory synthetic check).

Checks: valid JSON, message structure, tool defined, arguments match the schema,
every tool call answered by a tool message, duplicate chats, broken Turkish characters,
and (optionally) leakage of the hidden Week 4 benchmark questions.

    python kontrol.py data/altin.jsonl
    python kontrol.py data/sohbetler.jsonl --bench ../sorular.csv --rapor rapor/kontrol.md
"""
import argparse
import collections
import csv
import hashlib
import json
import re
import sys

from tools import TOOL_NAMES

sys.stdout.reconfigure(encoding="utf-8")
BOZUK = re.compile(r"Ã.|Ä[±°Ÿž\x9f]|Å[Ÿž\x9f]|�|\w\?\w")
TIPLER = {"string": str, "integer": int, "number": (int, float)}


def arguman_hatalari(args, sema):
    h = []
    props, zorunlu = sema.get("properties", {}), sema.get("required", [])
    for z in zorunlu:
        if z not in args:
            h.append(f"zorunlu argüman eksik: {z}")
    for ad, v in args.items():
        if ad not in props:
            h.append(f"şemada olmayan argüman: {ad}")
            continue
        p = props[ad]
        tip = TIPLER.get(p.get("type"))
        if tip and (not isinstance(v, tip) or isinstance(v, bool)):
            h.append(f"{ad} tipi yanlış ({type(v).__name__}, beklenen {p['type']})")
        if "enum" in p and v not in p["enum"]:
            h.append(f"{ad} izinli değerlerde değil: {v!r}")
    return h


def sohbet_kontrol(kayit):
    h = []
    msgs, tools = kayit.get("messages"), kayit.get("tools")
    if kayit.get("kaynak") not in ("insan", "ai"):
        h.append("kaynak insan/ai değil")
    if kayit.get("kontrol") not in ("ok", "duzeltildi", "-"):
        h.append(f"kontrol etiketi geçersiz: {kayit.get('kontrol')!r} (sil olanlar dosyadan çıkarılmalı)")
    if not isinstance(msgs, list) or len(msgs) < 3:
        return h + ["messages eksik ya da çok kısa"]
    if not tools:
        h.append("tools alanı yok")
    semalar = {t["function"]["name"]: t["function"]["parameters"] for t in (tools or [])}
    if msgs[0].get("role") != "system":
        h.append("ilk mesaj system değil")
    bekleyen = []
    for i, m in enumerate(msgs):
        rol = m.get("role")
        if rol not in ("system", "user", "assistant", "tool"):
            h.append(f"[{i}] bilinmeyen rol: {rol}")
            continue
        if rol == "assistant" and m.get("tool_calls"):
            if bekleyen:
                h.append(f"[{i}] önceki tool çağrısına cevap gelmeden yeni çağrı")
            for c in m["tool_calls"]:
                fn = c.get("function", {})
                ad, args = fn.get("name"), fn.get("arguments")
                if isinstance(args, str):
                    try:
                        args = json.loads(args)
                    except json.JSONDecodeError:
                        h.append(f"[{i}] {ad}: arguments JSON değil")
                        continue
                if ad not in semalar or ad not in TOOL_NAMES:
                    h.append(f"[{i}] tanımsız tool: {ad}")
                    continue
                h += [f"[{i}] {ad}: {e}" for e in arguman_hatalari(args or {}, semalar[ad])]
                bekleyen.append(ad)
        elif rol == "tool":
            if not bekleyen:
                h.append(f"[{i}] çağrı olmadan tool mesajı")
            elif m.get("name") != bekleyen[0]:
                h.append(f"[{i}] tool adı çağrıyla uyuşmuyor ({m.get('name')} ≠ {bekleyen[0]})")
            if bekleyen:
                bekleyen.pop(0)
        elif rol in ("user", "assistant"):
            if bekleyen and rol == "user":
                h.append(f"[{i}] tool sonucu gelmeden kullanıcı mesajı")
            if not (m.get("content") or "").strip():
                h.append(f"[{i}] boş {rol} mesajı")
        if BOZUK.search(m.get("content") or ""):
            h.append(f"[{i}] bozuk Türkçe karakter şüphesi: {BOZUK.search(m['content']).group()!r}")
    if bekleyen:
        h.append("cevapsız tool çağrısı")
    son = msgs[-1]
    if son.get("role") != "assistant" or son.get("tool_calls"):
        h.append("son mesaj asistanın metin cevabı değil")
    return h


TURLER = [("JSON", "JSON geçersiz"), ("tanımsız tool", "tanımsız tool"), ("argüman", "argüman şemaya uymuyor"),
          ("tipi", "argüman şemaya uymuyor"), ("izinli", "argüman şemaya uymuyor"), ("tekrar", "tekrar eden sohbet"),
          ("Türkçe", "bozuk Türkçe karakter"), ("sızıntı", "benchmark sızıntısı"), ("tool", "tool sırası bozuk"),
          ("çağrı", "tool sırası bozuk"), ("etiket", "etiket hatası"), ("kaynak", "etiket hatası")]


def hata_turu(e):
    return next((ad for k, ad in TURLER if k in e), "yapı hatası")


def iz(kayit):
    metin = " ".join((m.get("content") or "").lower() for m in kayit["messages"] if m["role"] in ("user", "assistant"))
    return hashlib.md5(re.sub(r"\W+", " ", metin).strip().encode()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dosya")
    ap.add_argument("--bench", help="Week 4 gizli sorular.csv: sızıntı kontrolü")
    ap.add_argument("--rapor", help="Markdown raporu buraya yaz")
    a = ap.parse_args()

    kayitlar, hatalar = [], collections.defaultdict(list)
    for no, satir in enumerate(open(a.dosya, encoding="utf-8"), 1):
        if not satir.strip():
            continue
        try:
            k = json.loads(satir)
        except json.JSONDecodeError as e:
            hatalar[no].append(f"JSON geçersiz: {e.msg}")
            continue
        kayitlar.append((no, k))
        hatalar[no] += sohbet_kontrol(k)

    gorulen = {}
    for no, k in kayitlar:
        if "messages" not in k:
            continue
        d = iz(k)
        if d in gorulen:
            hatalar[no].append(f"tekrar eden sohbet (satır {gorulen[d]} ile aynı)")
        else:
            gorulen[d] = no

    if a.bench:
        sorular = [re.sub(r"\s+", " ", r["soru"].lower())[:70] for r in csv.DictReader(open(a.bench, encoding="utf-8"))]
        for no, k in kayitlar:
            metin = re.sub(r"\s+", " ", " ".join((m.get("content") or "").lower() for m in k.get("messages", [])))
            for s in sorular:
                if len(s) > 30 and s in metin:
                    hatalar[no].append("Week 4 gizli benchmark sorusu sohbette geçiyor (sızıntı)")
                    break

    n = len(kayitlar)
    kaynak = collections.Counter(k.get("kaynak") for _, k in kayitlar)
    kontrol = collections.Counter(k.get("kontrol") for _, k in kayitlar)
    tool_kullanim = collections.Counter()
    tool_sohbet = 0
    for _, k in kayitlar:
        adlar = [c["function"]["name"] for m in k.get("messages", []) for c in (m.get("tool_calls") or [])]
        tool_sohbet += bool(adlar)
        tool_kullanim.update(adlar)
    hatali = {no: h for no, h in hatalar.items() if h}
    tur = collections.Counter(hata_turu(e) for h in hatali.values() for e in h)

    satirlar = [
        f"# Kontrol raporu · {a.dosya}", "",
        f"- Sohbet: **{n}** · insan {kaynak.get('insan', 0)} · ai {kaynak.get('ai', 0)}",
        f"- Kontrol etiketi: ok {kontrol.get('ok', 0)} · duzeltildi {kontrol.get('duzeltildi', 0)} · - {kontrol.get('-', 0)}",
        f"- Tool çağrısı olan sohbet: **{tool_sohbet}/{n}** (%{100 * tool_sohbet / max(n, 1):.0f}; hedef ≥ %40)",
        "- Tool kullanımı: " + ", ".join(f"{k} {v}" for k, v in tool_kullanim.most_common()),
        f"- Hatalı sohbet: **{len(hatali)}**", "",
    ]
    if tur:
        satirlar += ["## En sık hata türleri", ""] + [f"- {k}: {v}" for k, v in tur.most_common(5)] + [""]
    if hatali:
        satirlar += ["## Hatalar", ""]
        for no, h in sorted(hatali.items()):
            satirlar += [f"- satır {no}: " + "; ".join(h)]
    print("\n".join(satirlar))
    if a.rapor:
        from pathlib import Path
        Path(a.rapor).parent.mkdir(parents=True, exist_ok=True)
        Path(a.rapor).write_text("\n".join(satirlar) + "\n", encoding="utf-8")
    sys.exit(1 if hatali else 0)


if __name__ == "__main__":
    main()
