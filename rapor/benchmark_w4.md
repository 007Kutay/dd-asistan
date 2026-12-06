# Week 4 benchmark: base vs fine-tuned

Same 30 questions (`--sample30`, seed 42, stratified by sub-category and difficulty) from the hidden
153-question differential equations benchmark. Ollama on a laptop RTX 4060, temperature 0,
max 8000 tokens. Scored by code from the last `CEVAP:` line, 0.1% relative tolerance.

| Model | Accuracy | Hard | Format errors | Avg. answer tokens | Sec / question |
|---|---|---|---|---|---|
| Qwen3-4B-Instruct-2507, base | 73.3% | 20% | 5 | 2943 | 44.6 |
| Qwen3-4B, fine-tuned v1 | 30.0% | 10% | 7 | 806 | 13.9 |
| Qwen3-4B, fine-tuned v2 | 23.3% | 0% | 7 | 1567 | 26.5 |
| Llama-3.2-3B-Instruct, base | 0.0% | 0% | 28 | 6341 | 73.0 |
| Llama-3.2-3B, fine-tuned v1 | 0.0% | 0% | 30 | 680 | 9.9 |

Notes

- v1 lost 43 points. Most of the drop is wrong answers, not format errors. Answers became 3.7x shorter.
- v2 (1 epoch, fewer tool chats, 20 worked solutions) brought answer length back to 1567 tokens,
  but accuracy did not recover. The 30.0% vs 23.3% gap is 2 questions out of 30, within noise.
- Fine-tuned Llama never writes the `CEVAP:` line and its arithmetic breaks
  (it writes "4e⁴ ≈ 4.3679"; the value is about 218).
- Base Llama fails differently: it loops until the token limit.

## Deployment bug

The first fine-tuned Qwen run scored 0/30 with empty answers. Ollama gave the GGUF pulled from
Hugging Face the wrong chat template: it treated the model as a thinking model and the model echoed
the prompt into the `thinking` field. Rebuilding the Ollama model with the base model's template fixed it:

```powershell
ollama show qwen3:4b-instruct-2507-q4_K_M --modelfile > base.mf
# replace the FROM line with hf.co/007Kutay/dd-asistan-qwen3-4b-GGUF:latest, save as ft.mf
ollama create dd-asistan-qwen -f ft.mf
```

All fine-tuned numbers above come from models rebuilt this way.
