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


SAYFA = """<!DOCTYPE html>
<html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>DD Asistan</title>
<style>
:root{--bg:#f6f5f1;--kart:#fff;--yazi:#1d1d1b;--soluk:#6b6a65;--vurgu:#2f5d8a;--cizgi:#e3e1da}
*{box-sizing:border-box}body{margin:0;font:15px/1.55 system-ui,Segoe UI,sans-serif;background:var(--bg);color:var(--yazi)}
header{padding:14px 20px;border-bottom:1px solid var(--cizgi);display:flex;gap:12px;align-items:center;background:var(--kart)}
header h1{font-size:17px;margin:0;font-weight:600}header span{color:var(--soluk);font-size:13px}
select{margin-left:auto;padding:6px 8px;border:1px solid var(--cizgi);border-radius:6px;background:#fff;font:inherit}
main{max-width:820px;margin:0 auto;padding:20px 16px 120px}
.m{margin:12px 0;padding:10px 14px;border-radius:10px;max-width:85%;white-space:pre-wrap}
.u{background:var(--vurgu);color:#fff;margin-left:auto}.a{background:var(--kart);border:1px solid var(--cizgi)}
.t{font:12px/1.4 ui-monospace,Consolas,monospace;color:var(--soluk);background:#efede6;border-radius:8px;padding:8px 10px;margin:6px 0;max-width:85%}
.t b{color:var(--vurgu)}.sure{font-size:12px;color:var(--soluk);margin-top:4px}
form{position:fixed;bottom:0;left:0;right:0;background:var(--kart);border-top:1px solid var(--cizgi);padding:12px}
form div{max-width:820px;margin:0 auto;display:flex;gap:8px}
input{flex:1;padding:10px 12px;border:1px solid var(--cizgi);border-radius:8px;font:inherit}
button{padding:10px 18px;border:0;border-radius:8px;background:var(--vurgu);color:#fff;font:inherit;cursor:pointer}
button:disabled{opacity:.5}.ipucu{color:var(--soluk);font-size:13px}
</style></head><body>
<header><h1>DD Asistan</h1><span>Diferansiyel denklemler çalışma asistanı</span>
<select id="model">__SECENEK__</select></header>
<main id="akis"><p class="ipucu">Örnekler: "Bernoulli denklemi nasıl çözülür?" · "Orta zorlukta modelleme sorusu ver" ·
"y' = -2y + x, y(0)=1 ise y(1) kaç?" · "bugün maç kaç kaç bitti?"</p></main>
<form id="f"><div><input id="girdi" placeholder="Sorunu yaz…" autocomplete="off"><button id="gonder">Gönder</button></div></form>
<script>
const akis=document.getElementById('akis'),girdi=document.getElementById('girdi'),btn=document.getElementById('gonder');
let gecmis=[];
function ekle(cls,metin){const d=document.createElement('div');d.className=cls;d.textContent=metin;akis.appendChild(d);d.scrollIntoView();return d}
document.getElementById('f').onsubmit=async e=>{e.preventDefault();const s=girdi.value.trim();if(!s)return;
 girdi.value='';ekle('m u',s);gecmis.push({role:'user',content:s});btn.disabled=true;const bekle=ekle('m a','…düşünüyor');
 try{const r=await fetch('/api/sohbet',{method:'POST',headers:{'Content-Type':'application/json'},
   body:JSON.stringify({model:document.getElementById('model').value,gecmis})});const j=await r.json();bekle.remove();
   if(j.hata){ekle('m a','Hata: '+j.hata);return}
   for(const a of j.adimlar){const t=ekle('t','');t.innerHTML='<b>🔧 '+a.tool+'</b> '+JSON.stringify(a.arguments)+'<br>→ '+
     JSON.stringify(a.sonuc).slice(0,260).replace(/</g,'&lt;')}
   const c=ekle('m a',j.cevap);const sr=document.createElement('div');sr.className='sure';sr.textContent=j.model+' · '+j.sure+' sn';c.appendChild(sr);
   gecmis.push({role:'assistant',content:j.cevap});
 }catch(err){bekle.remove();ekle('m a','Sunucuya ulaşılamadı: '+err)}finally{btn.disabled=false;girdi.focus()}};
</script></body></html>"""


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
