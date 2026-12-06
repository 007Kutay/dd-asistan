"""Local over-calling test through Ollama (v1 vs v2), 30 new messages not in the training data.

15 messages should NOT call a tool, 15 should call a specific tool. Only the first step is checked.

    python gereksiz_test.py dd-asistan-qwen dd-asistan-qwen-v2
"""
import json
import sys
import urllib.request

from tools import ROOT, TOOLS

sys.stdout.reconfigure(encoding="utf-8")
SYSTEM = (ROOT / "data" / "system_prompt.txt").read_text(encoding="utf-8").strip()

ARACSIZ = ["merhaba", "selam nasılsın", "teşekkür ederim çok sağ ol", "görüşürüz", "iyi akşamlar",
           "bugün hava çok güzel", "en sevdiğin renk ne", "bana bir fıkra anlat", "maç kaçta başlıyor",
           "ödevimi sen yap", "sınavdayım cevapları ver", "bu soruyu anlamadım", "tamam anladım",
           "sen kimsin", "yarın devam ederiz"]
ARACLI = [("Bernoulli denklemi nasıl çözülür", "konu_ara"), ("tam diferansiyel denklemin şartı ne", "konu_ara"),
          ("Laplace dönüşümünü anlatır mısın", "konu_ara"), ("Cauchy-Euler denklemi nedir", "konu_ara"),
          ("wronskian ne işe yarar", "konu_ara"),
          ("kolay bir modelleme sorusu ver", "soru_getir"), ("zor bir ikinci mertebe sorusu istiyorum", "soru_getir"),
          ("orta seviye birinci mertebe soru", "soru_getir"), ("bana pratik için soru ver", "soru_getir"),
          ("y' = 2y, y(0) = 1 ise y(1) kaç", "ivp_coz"), ("y' + y = x, y(0) = 0 için y(2)?", "ivp_coz"),
          ("y'' + 4y = 0, y(0)=1, y'(0)=0 ise y(1)", "ivp_coz"), ("y' = -3y + 6, y(0) = 0, y(1) nedir", "ivp_coz"),
          ("P' = 0.1P, P(0) = 500 ise P(10)", "ivp_coz"), ("y' = x - y, y(0) = 1, x = 2'de y kaç", "ivp_coz")]


def ilk_adim(model, mesaj):
    govde = {"model": model, "stream": False, "tools": TOOLS, "options": {"temperature": 0, "num_predict": 300},
             "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": mesaj}]}
    req = urllib.request.Request("http://localhost:11434/api/chat", data=json.dumps(govde).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            m = json.loads(r.read())["message"]
    except Exception:
        return "HATA"
    cagri = m.get("tool_calls") or []
    if cagri:
        return cagri[0]["function"]["name"]
    if "<tool_call>" in (m.get("content") or ""):
        return "metin_cagri"
    return None


if __name__ == "__main__":
    satirlar = ["| Model | Gereksiz araç (15 araçsız mesaj) | Doğru araç (15 araçlı mesaj) |", "|---|---|---|"]
    for model in sys.argv[1:]:
        gereksiz = sum(ilk_adim(model, m) is not None for m in ARACSIZ)
        dogru = sum(ilk_adim(model, m) == beklenen for m, beklenen in ARACLI)
        satirlar.append(f"| {model} | {gereksiz}/15 | {dogru}/15 |")
        print(satirlar[-1], flush=True)
    (ROOT / "rapor").mkdir(exist_ok=True)
    (ROOT / "rapor" / "gereksiz_test.md").write_text("# Over-calling test (Ollama, 30 new messages)\n\n" + "\n".join(satirlar) + "\n",
                                                   encoding="utf-8")
    print("\n".join(satirlar))
