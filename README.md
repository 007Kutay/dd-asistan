# dd-asistan · Differential Equations Study Assistant

NEXA Fellowship · Week 5 · Kutay Necdet Şen

A Turkish study assistant for an undergraduate differential equations course. It explains
methods, gives practice problems, checks a student's answer and verifies numeric results
with **real tools** (SQLite + SciPy). This repository holds the tool-calling chat dataset,
its quality checks and, later in the week, the fine-tuning and evaluation steps.

> Work in progress. Sections marked *TBD* are filled in during the week.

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

## Results

*TBD:* base vs fine-tuned models on the Week 4 benchmark, tool-call accuracy, format errors.

## License

Code: MIT · Dataset: CC BY 4.0
