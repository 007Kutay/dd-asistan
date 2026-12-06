"""Over-calling test on the 30 hand-written chats (data/altin_insan.jsonl).

None of these messages needs a tool. Counts how often each model still calls one (first step, Ollama).

    python insan_test.py dd-asistan-qwen dd-asistan-qwen-v2
"""
import json
import sys

from gereksiz_test import ilk_adim
from tools import ROOT

sys.stdout.reconfigure(encoding="utf-8")
mesajlar = [next(m["content"] for m in json.loads(l)["messages"] if m["role"] == "user")
            for l in open(ROOT / "data" / "altin_insan.jsonl", encoding="utf-8")]
satirlar = ["| Model | Tool called on 30 hand-written no-tool messages |", "|---|---|"]
for model in sys.argv[1:]:
    n = sum(ilk_adim(model, m) is not None for m in mesajlar)
    satirlar.append(f"| {model} | {n}/{len(mesajlar)} |")
    print(satirlar[-1], flush=True)
(ROOT / "rapor" / "insan_test.md").write_text("# Over-calling on the hand-written set\n\n" + "\n".join(satirlar) + "\n", encoding="utf-8")
