# Week 4 benchmark · base vs fine-tuned

Same 30 questions (`--sample30`, seed 42, stratified by sub-category × difficulty) from the hidden
153-question differential equations benchmark. Local run with Ollama on an RTX 4060 laptop,
temperature 0, max 8000 tokens, scored by code from the last `CEVAP:` line (0.1% tolerance).

| Model | Accuracy | Hard | Format errors | Avg. answer tokens | Sec / question |
|---|---|---|---|---|---|
| Qwen3-4B-Instruct-2507 (base) | **73.3%** | 20% | 5 | 2943 | 44.6 |
| Qwen3-4B · dd-asistan (fine-tuned) | 30.0% | 10% | 7 | 806 | 13.9 |
| Llama-3.2-3B-Instruct (base) | 0.0% | 0% | 28 | 6341 | 73.0 |
| Llama-3.2-3B · dd-asistan (fine-tuned) | 0.0% | 0% | 30 | 680 | 9.9 |

- Qwen lost 43 points. Most of the drop is wrong answers, not format: the model learned the short
  2–4 sentence tutoring style and stopped reasoning at length (2943 → 806 tokens).
- Fine-tuned Llama never writes the `CEVAP:` line: it answers in the tutoring style and ignores the
  benchmark instruction. Its math is also broken (e.g. "4e⁴ ≈ 4.3679"; 4e⁴ ≈ 218).
- Base Llama fails differently: it loops ("Step 153…") until the token limit (see Week 4).

## Deployment bug found on the way

The first fine-tuned Qwen run scored **0/30 with empty answers**. The GGUF pulled from Hugging Face
got the wrong chat template in Ollama (treated as a thinking model; the model echoed the prompt into
the `thinking` field). Fixed by rebuilding the Ollama model with the base model's template:

```powershell
ollama show qwen3:4b-instruct-2507-q4_K_M --modelfile > base.mf
# replace the FROM line with hf.co/007Kutay/dd-asistan-qwen3-4b-GGUF:latest → ft.mf
ollama create dd-asistan-qwen -f ft.mf
```
The 30% above is the fixed run. The same fix was applied to Llama before its run.
