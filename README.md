---
license: cc-by-4.0
language:
- tr
task_categories:
- text-generation
tags:
- tool-calling
- function-calling
- differential-equations
- education
- synthetic
pretty_name: DD Asistan · Turkish tool-calling chats for a differential equations tutor
size_categories:
- n<1K
configs:
- config_name: default
  data_files:
  - split: train
    path: train.jsonl
  - split: test
    path: test.jsonl
---

# DD Asistan · Tool-calling chat dataset (Turkish)

305 Turkish chats between a university student and a **differential equations study assistant**
that uses four real tools. Built for NEXA Fellowship Week 5 to fine-tune small open models for tool calling.

Code, tools and scripts: [github.com/007Kutay/dd-asistan](https://github.com/007Kutay/dd-asistan)

## Tools

| Tool | Arguments | What it does |
|---|---|---|
| `konu_ara` | `sorgu` | Searches the course notes (27 topics) and returns a summary + key formula |
| `soru_getir` | `kategori` (birinci_mertebe / modelleme / ikinci_mertebe), `zorluk` (1–3) | Returns a practice question without its answer |
| `ivp_coz` | `f`, `mertebe`, `x0`, `y0`, `yp0`, `x_hedef` | Solves a 1st/2nd-order initial value problem numerically (SciPy) |
| `cevap_kontrol` | `soru_id`, `cevap` | Checks a student's numeric answer (0.1% tolerance) |

Every tool message in the data is the **real output** of these tools, not invented text.

## Format

One chat per line: OpenAI-style `messages` + `tools`, plus metadata.

```json
{"messages": [
  {"role": "system", "content": "Sen bir diferansiyel denklemler çalışma asistanısın..."},
  {"role": "user", "content": "y'=3y y(0)=2 için y(0,5) nedir"},
  {"role": "assistant", "tool_calls": [{"type": "function", "function": {"name": "ivp_coz",
     "arguments": {"f": "3*y", "mertebe": 1, "x0": 0, "y0": 2, "x_hedef": 0.5}}}]},
  {"role": "tool", "name": "ivp_coz", "content": "{\"x_hedef\": 0.5, \"y\": 8.963378}"},
  {"role": "assistant", "content": "y(0,5) ≈ 8,9634. Analitik çözüm y = 2e^{3x}..."}],
 "tools": [...], "kaynak": "ai", "kontrol": "-", "bolum": "train"}
```

| Field | Values |
|---|---|
| `kaynak` | `ai` for every chat (see provenance) |
| `kullanici_mesaji` | `insan` on the 40 real-question chats |
| `kontrol` | `ok` / `duzeltildi` = read in human review, `-` = not reviewed |
| `senaryo` | synthetic scenario type |
| `bolum` | `train` / `test` |

## Provenance (honest labelling)

| Part | Count | How it was made |
|---|---|---|
| Real-question chats | 40 | Student messages are real questions from public video comments (no names, lightly edited). Assistant replies were drafted by an AI and kept; math checked with SymPy |
| Synthetic chats | 265 | Written by Claude Opus 5.5 from scenario specs, using the 40 real-question chats as style examples. Numbers come from the real tools |
| Reviewed in human review | 64 (24% of synthetic) | Labelled ok / duzeltildi / sil |

There is **no fully hand-written golden set**. Every assistant turn was written by an AI.

## Composition

| Scenario | Chats | Tools |
|---|---|---|
| Topic questions | 100 | `konu_ara` |
| Practice question | 35 | `soru_getir` |
| Practice + answer check | 45 | `soru_getir` → `cevap_kontrol` |
| Numeric IVP | 60 | `ivp_coz` (incl. 5 asking for missing info first) |
| Tool error (unknown parameter, blow-up) | 8 | `ivp_coz` |
| Greetings, off-topic, homework refusal, missing info | 57 | none |

Chats with at least one tool call: **247 / 305 (81%)**. Split: **275 train / 30 test**.
Test = 20 real-question chats + 10 reviewed synthetic chats that cover the other three tools.

## Quality checks (`kontrol.py`)

Valid JSON · tool defined · arguments match the JSON schema (types, enums, required) · every call
answered by a tool message · duplicate chats · broken Turkish characters · leakage of the hidden
Week 4 benchmark questions. Result: **0 errors**.

## Limitations

- All assistant replies are AI-written; style may be more uniform than real tutoring.
- `konu_ara` covers only 27 topics; questions outside them get a "not in my notes" reply.
- The practice bank is the public 50-question NEXA-Bench demo set (`sorular/007Kutay.csv`); the hidden 153-question benchmark is not included.

## License

CC BY 4.0
