# dd-asistan

A Turkish study assistant for an undergraduate differential equations course, built on small
open models fine-tuned for tool calling. NEXA Fellowship, Week 5.

The assistant explains methods from course notes, hands out practice problems, checks a student's
numeric answer and solves initial value problems numerically. It does this through four tools backed
by SQLite and SciPy. This repository contains the dataset and its checks, the fine-tuning notebook,
the evaluation scripts and results, and a local web demo.

| Resource | Link |
|---|---|
| Dataset | [huggingface.co/datasets/007Kutay/dd-asistan](https://huggingface.co/datasets/007Kutay/dd-asistan) |
| Qwen3-4B, fine-tuned v1 | [LoRA](https://huggingface.co/007Kutay/dd-asistan-qwen3-4b) · [GGUF](https://huggingface.co/007Kutay/dd-asistan-qwen3-4b-GGUF) |
| Qwen3-4B, fine-tuned v2 | [LoRA](https://huggingface.co/007Kutay/dd-asistan-qwen3-4b-v2) · [GGUF](https://huggingface.co/007Kutay/dd-asistan-qwen3-4b-v2-GGUF) |
| Llama-3.2-3B, fine-tuned v1 | [LoRA](https://huggingface.co/007Kutay/dd-asistan-llama3.2-3b) · [GGUF](https://huggingface.co/007Kutay/dd-asistan-llama3.2-3b-GGUF) |
| Week 4 benchmark used for evaluation | [github.com/007Kutay/dd-benchmark](https://github.com/007Kutay/dd-benchmark) |

## Results at a glance

| Qwen3-4B | Base | v1 | v2 |
|---|---|---|---|
| Right tool, held-out set | 5/27 | 27/27 | 27/27 |
| Right arguments, held-out set | 5/27 | 18/27 | 15/27 |
| Tool called on a no-tool message (15 new messages) | – | 15/15 | 13/15 |
| Tool called on a no-tool message (30 hand-written chats) | – | 30/30 | 30/30 |
| Week 4 math benchmark, 30 questions | 73.3% | 30.0% | 23.3% |
| Average answer length on the benchmark | 2943 tokens | 806 tokens | 1567 tokens |

Fine-tuning taught both models when and how to call the tools. It also cost most of the base
model's math ability and made the assistant call a tool for almost every message. A second training
run aimed at both problems changed answer length and over-calling a little, and did not recover accuracy.

## Contents

1. [Tools](#1-tools)
2. [Dataset](#2-dataset)
3. [Fine-tuning](#3-fine-tuning)
4. [Evaluation](#4-evaluation)
5. [Findings](#5-findings)
6. [Demo](#6-demo)
7. [Limitations](#7-limitations)
8. [Reproduce](#8-reproduce)

## 1. Tools

| Tool | Arguments | Returns | Backend |
|---|---|---|---|
| `konu_ara` | `sorgu` | Summary and key formula for the best-matching topic (27 topics) | SQLite, keyword match |
| `soru_getir` | `kategori`, `zorluk` | A practice question without its answer (50 questions) | SQLite |
| `ivp_coz` | `f`, `mertebe`, `x0`, `y0`, `yp0`, `x_hedef` | y(x_hedef) for a 1st or 2nd order IVP | SciPy `solve_ivp`, DOP853 |
| `cevap_kontrol` | `soru_id`, `cevap` | Whether the answer is within 0.1% of the key | SQLite |

Code: `tools.py`. The question bank is the public NEXA-Bench demo set (`sorular/007Kutay.csv`).
The hidden 153-question Week 4 benchmark is not used anywhere in the training data, and
`kontrol.py --bench` checks for leakage.

`konu_ara` is a small retrieval step: the assistant answers topic questions from the returned note
instead of from memory, and says so when a topic is not in the notes.

## 2. Dataset

Format: one chat per line, OpenAI-style `messages` plus `tools`, with metadata fields
`kaynak`, `kontrol`, `senaryo` and `bolum`.

| Part | Chats | Source |
|---|---|---|
| Real-question chats | 40 | Student messages taken from public comments under course videos, names removed. Assistant replies drafted with an AI model; math checked with SymPy. |
| Synthetic, v1 | 265 | Written with Claude Opus 5.5 from scenario specs in `spec/1-5`. The 40 real-question chats served as style examples. |
| Synthetic, v2 addition | 130 | 90 no-tool chats, 20 chats where a follow-up is answered without a tool, 20 worked step-by-step solutions (`spec/6-8`). |
| Hand-written set | 30 | Student and assistant turns written by hand in `insan_sohbet.txt`, converted with `insan_uret.py` (`data/altin_insan.jsonl`, `kaynak: insan`). All 30 are no-tool chats: greetings, thanks, off-topic and personal messages. Written after training, so used only for evaluation. |

Every tool message holds the real output of the tool. Specs leave placeholders such as `{y}` or
`{soru}`, and `sentetik_olustur.py` fills them by running the tool.

| | v1 | v2 |
|---|---|---|
| Training chats | 275 | 405 |
| Chats with at least one tool call | 80% | 64% |
| Test chats (unchanged) | 30 | 30 |

The test set holds 20 real-question chats and 10 reviewed synthetic chats that cover the other three
tools. Test chats are never used for training.

Quality checks (`kontrol.py`, report in `rapor/kontrol.md`): valid JSON, tool defined, arguments match
the JSON schema (types, enums, required fields), every call answered by a tool message, duplicate chats,
broken Turkish characters, benchmark leakage. Result on all files: 0 errors.
64 synthetic v1 chats (24%) were labelled in review with `inceleme.py`.

Labelling: in the training data every assistant turn was written by an AI model, so those chats
carry `kaynak: ai`; the 40 real-question chats also carry `kullanici_mesaji: insan`. The 30 chats in
`data/altin_insan.jsonl` are fully hand-written and carry `kaynak: insan`.

## 3. Fine-tuning

Notebook: `colab/dd_asistan_finetune.ipynb`. Free Colab T4, Unsloth, 4-bit base weights,
LoRA r=16 and alpha 16 on all attention and MLP projections, learning rate 2e-4, batch 2 with
4 gradient accumulation steps, max length 2048, loss on assistant turns only. Each run exports a
LoRA adapter and a q4_k_m GGUF for Ollama.

| Run | Base | Data | Epochs | Time on T4 |
|---|---|---|---|---|
| Qwen v1 | Qwen3-4B-Instruct-2507 | 275 chats, 80% tool | 3 | not recorded |
| Llama v1 | Llama-3.2-3B-Instruct | 275 chats, 80% tool | 3 | 14.1 min |
| Qwen v2 | Qwen3-4B-Instruct-2507 | 405 chats, 64% tool | 1 | 9.2 min |

Why these two bases: Qwen3-4B has native tool calling and scored 73.3% on the Week 4 sample.
Llama-3.2-3B is a different family and scored 0% on Week 4 because it loops, which shows how
fine-tuning behaves on a weak base.

## 4. Evaluation

### Held-out tool-call test

30 chats, first assistant step. Details in `rapor/tool_testi.md`.

| Model | Right tool | Right arguments | Unneeded tool call |
|---|---|---|---|
| Qwen3-4B base | 5/27 | 5/27 | 0/3 |
| Qwen3-4B v1 | 27/27 | 18/27 | 3/3 |
| Qwen3-4B v2 | 27/27 | 15/27 | 3/3 |
| Llama-3.2-3B base | 10/27 | 3/27 | 3/3 |
| Llama-3.2-3B v1 | 27/27 | 12/27 | 1/3 |

Qwen arguments are scored with `tool_puanla.py`: SymPy for equations, and a search query counts as
correct when it returns the same note as the reference. Llama arguments are strict text matches,
so they are a lower bound.

### Over-calling test

15 messages that need no tool and 15 that need one, none of them in the training data
(`gereksiz_test.py`, run through Ollama).

| Model | Tool called on a no-tool message | Right tool on a tool message |
|---|---|---|
| Qwen3-4B v1 | 15/15 | 15/15 |
| Qwen3-4B v2 | 13/15 | 15/15 |

The same check on the 30 hand-written chats (`insan_test.py`), none of which needs a tool:

| Model | Tool called |
|---|---|
| Qwen3-4B v1 | 30/30 |
| Qwen3-4B v2 | 30/30 |

### Week 4 math benchmark

The same 30 questions for every model, run locally with Ollama on a laptop RTX 4060.
Details in `rapor/benchmark_w4.md`.

| Model | Accuracy | Format errors | Avg. tokens | Sec / question |
|---|---|---|---|---|
| Qwen3-4B base | 73.3% | 5 | 2943 | 44.6 |
| Qwen3-4B v1 | 30.0% | 7 | 806 | 13.9 |
| Qwen3-4B v2 | 23.3% | 7 | 1567 | 26.5 |
| Llama-3.2-3B base | 0.0% | 28 | 6341 | 73.0 |
| Llama-3.2-3B v1 | 0.0% | 30 | 680 | 9.9 |

## 5. Findings

**Tool use is learned quickly.** 275 chats were enough for both models to pick the right tool on
all 27 held-out cases, from 5 and 10 before training.

**General ability drops sharply.** Qwen v1 lost 43 points on the math benchmark. Its answers became
3.7 times shorter: it adopted the 2-4 sentence tutoring style of the data and stopped working
through problems. Fine-tuned Llama ignores the benchmark's answer-format instruction entirely.

**Over-calling follows the data mix, and is hard to undo.** With 80% tool chats, v1 called a tool
for 15 of 15 messages that needed none. Cutting the share to 64% in v2 reduced this to 13 of 15 on
those messages, but on 30 hand-written messages both versions still called a tool every time.
Lowering the tool share to 64% was not enough; the next attempt should go much lower or add a
negative signal for unneeded calls.

**Longer answers did not bring accuracy back.** v2 added 20 worked solutions and trained for one
epoch. Answer length roughly doubled, but accuracy stayed low (23.3% against 30.0%, a gap of
2 questions out of 30). The damage seems to come from the fine-tune itself rather than from
answer length. Next candidates: a lower LoRA rank or learning rate, and mixing general math
solutions into the training data.

**Calling a tool is not the same as finishing the turn.** In the demo, v1 picks the right tool,
but after the tool result it often keeps generating instead of answering. The demo handles this
by switching tools off for the second step.

**Packaging can fake a result.** The first fine-tuned Qwen run scored 0/30 with empty answers
because Ollama applied the wrong chat template to the GGUF. Rebuilding the model with the base
template fixed it. Raw outputs were checked before any score was reported.

## 6. Demo

![Demo UI](docs/demo_ui.png)

`app.py` serves a chat page (`arayuz.html`) and connects it to a model in Ollama and to the real
tools. Only the Python standard library is used. Each tool call and its result appear in the chat.
If the model fails to answer after a tool result, the reply is built from the tool output and is
marked `[şablon cevap]`.

| Message | Tool called by v1 | Outcome |
|---|---|---|
| Bernoulli denklemi nasıl çözülür? | `konu_ara("bernoulli")` | Correct method and formula, 5.9 s |
| orta zorlukta modelleme sorusu ver | `soru_getir("modelleme", 2)` | Cooling problem with a hint, 5.8 s |
| y' = -2y + x, y(0)=1 ise y(1) kaç? | `ivp_coz(...)` | y(1) ≈ 0.4192, correct, 6.8 s |
| bugün maç kaç kaç bitti? | none | Refuses, with a garbled sentence |
| selam | `konu_ara("denklem sistemi")` | Unneeded tool call |

```powershell
ollama create dd-asistan-qwen -f ft.mf   # Modelfile with the base template, see rapor/benchmark_w4.md
python build_db.py
python app.py                            # open http://localhost:8000
```

## 7. Limitations

- Training data has no hand-written assistant turns. The 30 hand-written chats came after training and are all no-tool chats.
- No Claude or closed GPT model in the comparison. The project used only free tools and APIs.
- The Week 4 comparison uses 30 of 153 questions to fit local GPU time. Differences of one or two questions are noise.
- The held-out set has only 3 no-tool chats; the over-calling tests add 15 scripted and 30 hand-written messages.
- Llama argument scores are strict text matches. Qwen v1 training time was not recorded.
- `konu_ara` uses keyword matching over 27 topics, not embeddings.

## 8. Reproduce

```bash
pip install -r requirements.txt
python build_db.py                # dd.db: 27 topics, 50 practice questions
python kartlardan_uret.py         # 40 real-question chats   -> data/altin.jsonl
python sentetik_olustur.py        # 265 synthetic chats      -> data/sentetik.jsonl
python inceleme.py hazirla        # review sheet; label ok / duzeltildi / sil
python inceleme.py uygula         #                          -> data/sentetik_kontrollu.jsonl
python bol.py                     # v1 split                 -> data/train.jsonl, data/test.jsonl
python v2_hazirla.py              # v2 training set          -> data/train_v2.jsonl
python kontrol.py data/train_v2.jsonl --rapor rapor/kontrol.md
```

Fine-tuning: open `colab/dd_asistan_finetune.ipynb` in Colab, set `MODEL` and `SURUM`, run all.
Evaluation: `tool_puanla.py` for the held-out test, `gereksiz_test.py` and `insan_test.py` for over-calling, and the
Week 4 `run_benchmark.py` and `score.py` for the math benchmark.

## License

Code: MIT. Dataset: CC BY 4.0.
