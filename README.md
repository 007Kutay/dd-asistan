# dd-asistan · Differential Equations Study Assistant

NEXA Fellowship · Week 5 · Kutay Necdet Şen

A Turkish study assistant for an undergraduate differential equations course. It explains
methods, gives practice problems, checks a student's answer and verifies numeric results
with **real tools** (SQLite + SciPy). This repository holds the tool-calling chat dataset and its
checks, the fine-tuning notebook, the evaluation, and a small full-stack demo.

| | Link |
|---|---|
| Dataset | [007Kutay/dd-asistan](https://huggingface.co/datasets/007Kutay/dd-asistan) |
| Fine-tuned Qwen3-4B | [LoRA](https://huggingface.co/007Kutay/dd-asistan-qwen3-4b) · [GGUF](https://huggingface.co/007Kutay/dd-asistan-qwen3-4b-GGUF) |
| Fine-tuned Llama-3.2-3B | [LoRA](https://huggingface.co/007Kutay/dd-asistan-llama3.2-3b) · [GGUF](https://huggingface.co/007Kutay/dd-asistan-llama3.2-3b-GGUF) |

## Main finding

**Fine-tuning taught the job and broke the rest.** After training on 275 chats, both models pick the
right tool 27/27 times (Qwen was 5/27, Llama 10/27). But on the Week 4 differential equations
benchmark, Qwen fell from **73% to 30%**: it learned the short tutoring style (2943 → 806 tokens per
answer) and stopped reasoning. Fine-tuned Llama ignores the benchmark's `CEVAP:` instruction
completely. Fine-tuned Qwen also calls a tool for every message, including off-topic ones.

**Honest labelling.** The 40 student messages are real questions (public video comments, no names). Their assistant replies were drafted by an AI and kept, so these chats are labelled `kaynak: ai` with `kullanici_mesaji: insan`. There is no fully hand-written golden set this week; this is a known limitation.

## Tools

| Tool | What it does | Backed by |
|---|---|---|
| `konu_ara(sorgu)` | Looks up a topic in the course notes; returns summary + key formula | SQLite `konular` table |
| `soru_getir(kategori, zorluk)` | Returns a practice question (no answer) | SQLite `sorular` table |
| `ivp_coz(f, mertebe, x0, y0, [yp0], x_hedef)` | Solves a 1st/2nd-order initial value problem numerically | SciPy `solve_ivp` (DOP853) |
| `cevap_kontrol(soru_id, cevap)` | Checks a student's numeric answer with 0.1% tolerance | SQLite `sorular` table |

The practice bank is the public 50-question demo set from
[NEXA-Bench](https://github.com/nexa-lab-ai/nexa-bench) (`sorular/007Kutay.csv`). The hidden
153-question Week 4 benchmark is **never** used in training data; `kontrol.py --bench` checks this.

## Dataset

`data/sohbetler.jsonl`, one conversation per line, OpenAI-style `messages` + `tools`, plus
`kaynak` (`insan` = hand-written, `ai` = synthetic) and `kontrol` (`ok` / `duzeltildi` / `-`).

| Part | Count | Notes |
|---|---|---|
| Real-question set (`data/altin.jsonl`) | 40 | Student messages from real questions; assistant replies AI-drafted (math checked with SymPy); tool outputs from the real tools |
| Synthetic (`data/sentetik.jsonl`) | 265 | Written by Claude Opus 5.5 from scenario specs (`spec/*.json`) using the 40 real-question chats as style examples; every tool result is computed by the real tools (`sentetik_olustur.py`). 64 chats (24%) read by hand with `inceleme.py` |
| Train / test | 275 / 30 | Test = 20 real-question chats + 10 reviewed synthetic chats covering the other three tools (`bol.py`) |

## How to run

```bash
pip install -r requirements.txt
python build_db.py                         # creates dd.db (topics + question bank)
python sohbet_yaz.py                       # write golden chats by hand
python kartlardan_uret.py                  # 40 real-question chats → data/altin.jsonl
python sentetik_olustur.py                 # 265 synthetic chats → data/sentetik.jsonl
python inceleme.py hazirla                 # review sheet (64 chats); label ok / duzeltildi / sil
python inceleme.py uygula                  # apply labels → data/sentetik_kontrollu.jsonl
python bol.py                              # data/sohbetler.jsonl, train.jsonl, test.jsonl
python kontrol.py data/sohbetler.jsonl --rapor rapor/kontrol.md   # JSON, tools, schema, duplicates, Turkish chars
```

## Fine-tuning (`colab/dd_asistan_finetune.ipynb`)

Free Colab T4 · Unsloth · 4-bit base · LoRA r=16, alpha 16, all attention + MLP projections ·
3 epochs · lr 2e-4 · batch 2 × grad-accum 4 · max length 2048 · loss on assistant turns only.
Exported to GGUF q4_k_m for Ollama. Llama training took 14.1 min.

| Base model | Why |
|---|---|
| Qwen3-4B-Instruct-2507 | Small model with native tool calling; 73% on our Week 4 sample before fine-tuning |
| Llama-3.2-3B-Instruct | Different family and tokenizer; scored 0% on Week 4 (loops), so it shows whether fine-tuning fixes or hurts a weak base |

## Results

### Tool-call test (30 held-out chats, first assistant step) · [details](rapor/tool_testi.md)

| Model | Right tool | Right arguments* | Unneeded tool call |
|---|---|---|---|
| Qwen3-4B base | 5/27 | 5/27 | 0/3 |
| Qwen3-4B fine-tuned | **27/27** | **18/27** | 3/3 |
| Llama-3.2-3B base | 10/27 | 3/27 | 3/3 |
| Llama-3.2-3B fine-tuned | **27/27** | 12/27 | 1/3 |

\*Qwen: fair scoring (`tool_puanla.py`: SymPy for equations, "same note found" for search queries).
Llama: strict text match from the notebook (detail file lost), so its argument score is a lower bound.

### Week 4 benchmark, same 30 questions · [details](rapor/benchmark_w4.md)

| Model | Accuracy | Format errors | Avg. tokens | Sec / question |
|---|---|---|---|---|
| Qwen3-4B base | **73.3%** | 5 | 2943 | 44.6 |
| Qwen3-4B fine-tuned | 30.0% | 7 | 806 | 13.9 |
| Llama-3.2-3B base | 0.0% | 28 | 6341 | 73.0 |
| Llama-3.2-3B fine-tuned | 0.0% | 30 | 680 | 9.9 |

Local: Ollama on a laptop RTX 4060, 14 GB RAM, temperature 0, scored by code.

### Lessons

1. **Style is learned before knowledge.** 275 short replies were enough to make both models answer
   briefly, which cost Qwen 43 points of math accuracy. Mixing in long step-by-step solutions and
   training for 1 epoch instead of 3 are the first things to try.
2. **Imbalanced data → over-calling.** 81% of chats contain a tool call; fine-tuned Qwen now calls
   `konu_ara` even for "my girlfriend left me". The 3 no-tool test chats are too few to be sure.
3. **Packaging can fake a result.** The first fine-tuned Qwen run scored 0/30 with empty answers
   because Ollama gave the GGUF the wrong chat template. Rebuilding it with the base model's
   template fixed it (see `rapor/benchmark_w4.md`). Always look at raw outputs before believing a score.

## Full-stack demo (`app.py`)

Browser chat UI → Python server (standard library only) → model in Ollama → real tools
(SQLite topics/questions, SciPy solver) → answer. Tool calls and results are shown in the chat.

```powershell
ollama create dd-asistan-qwen -f ft.mf   # see rapor/benchmark_w4.md
python build_db.py
python app.py                            # open http://localhost:8000
```

## Limitations

- No fully hand-written golden set: every assistant turn is AI-written (see the note above).
- No Claude or closed GPT model in the comparison: the work was kept fully free (no paid API).
- Week 4 comparison uses 30 of 153 questions to fit local GPU time.
- Llama's argument scores are strict text matches only.

## License

Code: MIT · Dataset: CC BY 4.0
