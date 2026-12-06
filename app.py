"""Full-stack demo: browser chat UI → Python backend → Ollama model → real tools (SQLite + SciPy).

    python build_db.py            # once
    python app.py                 # then open http://localhost:8000

Only the Python standard library is used for the server. The model runs in Ollama on this PC;
when it asks for a tool, the backend runs the real tool and sends the result back to the model.
"""
import json
import re
import sys
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from tools import ROOT, TOOLS, calistir

sys.stdout.reconfigure(encoding="utf-8")
OLLAMA = "http://localhost:11434/api/chat"
SYSTEM = (ROOT / "data" / "system_prompt.txt").read_text(encoding="utf-8").strip()
MODELLER = ["dd-asistan-qwen", "dd-asistan-llama", "qwen3:4b-instruct-2507-q4_K_M", "llama3.2:3b"]


def ollama(model, mesajlar, araclar=True, uzunluk=400):
    govde = {"model": model, "messages": mesajlar, "stream": False,
             "options": {"temperature": 0, "num_predict": uzunluk}}
    if araclar:
        govde["tools"] = TOOLS
    req = urllib.request.Request(OLLAMA, data=json.dumps(govde).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        m = json.loads(r.read())["message"]
    # Some GGUF templates leave the call as text: <tool_call>{...}</tool_call>. Parse it ourselves.
    if araclar and not m.get("tool_calls") and "<tool_call>" in (m.get("content") or ""):
        cagrilar = []
        for blok in re.findall(r"<tool_call>\s*(\{.*?\})\s*(?:</tool_call>|$)", m["content"], flags=re.S):
            try:
                j = json.loads(blok)
                cagrilar.append({"function": {"name": j["name"], "arguments": j.get("arguments", {})}})
            except (json.JSONDecodeError, KeyError):
                pass
        if cagrilar:
            m = {"role": "assistant", "content": "", "tool_calls": cagrilar}
    return m


def temiz(metin):
    """Drops tool-call text the model may still write in a plain reply."""
    metin = re.sub(r"<tool_call>.*?(</tool_call>|$)", "", metin or "", flags=re.S)
    return metin.strip()


def sohbet(model, gecmis):
    """Step 1: the model may call ONE tool. Step 2: tools are switched off and the model must answer.

    Why: the fine-tuned Qwen learned to start with a tool very well, but after the tool result it
    kept generating (another call, then more text) until the length limit. Turning tools off for the
    second step forces a plain reply. This is a demo safeguard and a finding in the report.
    """
    mesajlar = [{"role": "system", "content": SYSTEM}] + gecmis
    adimlar = []
    try:
        m = ollama(model, mesajlar)
    except urllib.error.HTTPError:
        m = ollama(model, mesajlar, araclar=False)
    cagrilar = m.get("tool_calls") or []
    if not cagrilar:
        return temiz(m.get("content")) or "(Model boş cevap verdi.)", adimlar
    c = cagrilar[0]
    ad, args = c["function"]["name"], c["function"].get("arguments") or {}
    if isinstance(args, str):
        args = json.loads(args or "{}")
    try:
        sonuc = calistir(ad, args)
    except Exception as e:  # wrong tool name or arguments: tell the model, keep going
        sonuc = json.dumps({"hata": f"{type(e).__name__}: {e}"}, ensure_ascii=False)
    adimlar.append({"tool": ad, "arguments": args, "sonuc": json.loads(sonuc)})
    # Step 2 · the tool result goes back as a plain message and tools stay off
    son_mesajlar = mesajlar + [{"role": "user", "content":
        f"[{ad} aracının sonucu]\n{sonuc}\n\nBu sonuca dayanarak öğrencinin son mesajına Türkçe, 2–4 cümlelik "
        "bir cevap yaz. Araç çağırma, sadece cevabı yaz."}]
    cevap = temiz(ollama(model, son_mesajlar, araclar=False, uzunluk=300).get("content"))
    if not cevap:
        cevap = "[şablon cevap: model araç sonucundan sonra metin üretemedi]\n" + sablon(ad, json.loads(sonuc))
    return cevap, adimlar


def sablon(ad, r):
    """Readable fallback built from the tool result. Marked as such in the UI."""
    if "hata" in r:
        return f"Araç hata verdi: {r['hata']}"
    if ad == "konu_ara":
        if not r.get("sonuclar"):
            return "Bu konu ders notlarında yok."
        k = r["sonuclar"][0]
        return f"{k['baslik']}: {k['ozet']} Formül: {k['formul']}"
    if ad == "soru_getir":
        return f"İşte bir soru ({r['soru_id']}): {r['soru']} Çözünce cevabını yaz, kontrol edeyim."
    if ad == "ivp_coz":
        return f"Sayısal çözüme göre y({r['x_hedef']}) ≈ {r['y']}."
    if ad == "cevap_kontrol":
        return "Doğru, tebrikler!" if r["dogru_mu"] else "Olmadı, adımlarını tekrar kontrol et."
    return json.dumps(r, ensure_ascii=False)


SAYFA = (ROOT / "arayuz.html").read_text(encoding="utf-8")


class Isleyici(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _yanit(self, kod, govde, tur="application/json"):
        veri = govde.encode("utf-8")
        self.send_response(kod)
        self.send_header("Content-Type", f"{tur}; charset=utf-8")
        self.send_header("Content-Length", str(len(veri)))
        self.end_headers()
        self.wfile.write(veri)

    def do_GET(self):
        secenek = "".join(f"<option>{m}</option>" for m in MODELLER)
        self._yanit(200, SAYFA.replace("__SECENEK__", secenek), "text/html")

    def do_POST(self):
        if self.path != "/api/sohbet":
            return self._yanit(404, "{}")
        istek = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        t0 = time.time()
        print(f"[{istek['model']}] istek alındı: {istek['gecmis'][-1]['content'][:60]!r}", flush=True)
        try:
            cevap, adimlar = sohbet(istek["model"], istek["gecmis"])
            govde = {"cevap": cevap, "adimlar": adimlar, "model": istek["model"], "sure": round(time.time() - t0, 1)}
            print(f"[{istek['model']}] {istek['gecmis'][-1]['content'][:60]!r} → {len(adimlar)} araç, {govde['sure']} sn")
        except Exception as e:
            govde = {"hata": f"{type(e).__name__}: {e}. Ollama açık mı, model adı doğru mu?"}
        self._yanit(200, json.dumps(govde, ensure_ascii=False))


if __name__ == "__main__":
    print("DD Asistan → http://localhost:8000  (durdurmak için pencereyi kapat)")
    ThreadingHTTPServer(("127.0.0.1", 8000), Isleyici).serve_forever()
