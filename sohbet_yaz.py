"""Hand-writing helper for the golden set (kaynak = insan).

You type every user and assistant message yourself. When the assistant should call a
tool, you pick the tool and type its arguments; the script runs the REAL tool and puts
its true output into the conversation. Nothing here is written by an AI.

    python sohbet_yaz.py

Commands at any prompt:  /iptal = discard this chat   /geri = remove the last turn
In assistant text, type \\n for a new line.
"""
import json
import sys

from tools import ROOT, TOOLS, calistir

sys.stdout.reconfigure(encoding="utf-8")
SYSTEM = (ROOT / "data" / "system_prompt.txt").read_text(encoding="utf-8").strip()
CIKTI = ROOT / "data" / "altin.jsonl"
SIRA = [t["function"] for t in TOOLS]


class Iptal(Exception):
    pass


class Geri(Exception):
    pass


def oku(etiket):
    s = input(etiket).strip()
    if s == "/iptal":
        raise Iptal
    if s == "/geri":
        raise Geri
    return s.replace("\\n", "\n")


def sayi(s):
    v = float(s.replace(",", "."))
    return int(v) if v.is_integer() else v


def arguman_al(fn):
    args, props = {}, fn["parameters"]["properties"]
    zorunlu = fn["parameters"]["required"]
    for ad, sema in props.items():
        ipucu = f" {sema['enum']}" if "enum" in sema else ""
        ek = "" if ad in zorunlu else " (boş = atla)"
        while True:
            s = oku(f"      {ad}{ipucu}{ek}: ")
            if not s and ad not in zorunlu:
                break
            try:
                v = sayi(s) if sema["type"] in ("number", "integer") else s
                if "enum" in sema and v not in sema["enum"]:
                    raise ValueError
                args[ad] = v
                break
            except ValueError:
                print("      ! geçersiz değer, tekrar yaz")
    return args


def tur_yaz(mesajlar):
    """One turn: user message, optional tool calls, assistant reply. Returns False when the chat ends."""
    kullanici = oku("\nKullanıcı> ")
    if not kullanici:
        return False
    yeni = [{"role": "user", "content": kullanici}]
    while True:
        menu = "  ".join(f"{i}={f['name']}" for i, f in enumerate(SIRA, 1))
        s = oku(f"  Tool? ({menu}, Enter=yok): ")
        if not s:
            break
        if s not in {str(i) for i in range(1, len(SIRA) + 1)}:
            continue
        fn = SIRA[int(s) - 1]
        args = arguman_al(fn)
        sonuc = calistir(fn["name"], args)
        print(f"  → {fn['name']} sonucu: {sonuc}")
        yeni.append({"role": "assistant", "tool_calls": [
            {"type": "function", "function": {"name": fn["name"], "arguments": args}}]})
        yeni.append({"role": "tool", "name": fn["name"], "content": sonuc})
    cevap = ""
    while not cevap:
        cevap = oku("Asistan> ")
    yeni.append({"role": "assistant", "content": cevap})
    mesajlar.extend(yeni)
    return True


def main():
    mevcut = sum(1 for _ in open(CIKTI, encoding="utf-8")) if CIKTI.exists() else 0
    print(f"Altın set: {CIKTI.name} · şu an {mevcut} sohbet. Hedef 30–40.")
    print("Kullanıcı satırını boş bırakınca sohbet kaydedilir. Ctrl+C = çıkış.")
    while True:
        print("\n" + "=" * 60 + f"\nSohbet #{mevcut + 1}")
        mesajlar = [{"role": "system", "content": SYSTEM}]
        turlar = []
        try:
            while True:
                once = len(mesajlar)
                try:
                    if not tur_yaz(mesajlar):
                        break
                    turlar.append(once)
                except Geri:
                    if turlar:
                        del mesajlar[turlar.pop():]
                        print("  (son tur silindi)")
        except Iptal:
            print("  (sohbet atıldı)")
            continue
        if len(mesajlar) < 3:
            print("  (boş sohbet, kaydedilmedi)")
            continue
        kayit = {"messages": mesajlar, "tools": TOOLS, "kaynak": "insan", "kontrol": "-"}
        with open(CIKTI, "a", encoding="utf-8") as f:
            f.write(json.dumps(kayit, ensure_ascii=False) + "\n")
        mevcut += 1
        print(f"  ✓ kaydedildi ({mevcut} sohbet)")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nÇıkıldı.")
