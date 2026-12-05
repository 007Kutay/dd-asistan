# dd-asistan · Differential Equations Study Assistant

NEXA Fellowship · Week 5 · Kutay Necdet Şen

**[English](#english) · [Türkçe](#türkçe)**

| | Link |
|---|---|
| Dataset · Veri seti | [007Kutay/dd-asistan](https://huggingface.co/datasets/007Kutay/dd-asistan) |
| Fine-tuned Qwen3-4B | [LoRA](https://huggingface.co/007Kutay/dd-asistan-qwen3-4b) · [GGUF](https://huggingface.co/007Kutay/dd-asistan-qwen3-4b-GGUF) |
| Fine-tuned Llama-3.2-3B | [LoRA](https://huggingface.co/007Kutay/dd-asistan-llama3.2-3b) · [GGUF](https://huggingface.co/007Kutay/dd-asistan-llama3.2-3b-GGUF) |
| Week 4 benchmark | [007Kutay/dd-benchmark](https://github.com/007Kutay/dd-benchmark) |

---

<a id="english"></a>
# English

## 1. What it is

A Turkish study assistant for an undergraduate differential equations course. It explains methods,
gives practice problems, checks a student's answer and solves initial value problems numerically,
using **four real tools** (SQLite + SciPy). The repo holds the tool-calling dataset and its checks,
the fine-tuning notebook, the evaluation and a full-stack demo.

## 2. Main finding

**Fine-tuning taught the job and broke the rest.**

| Got better | Got worse |
|---|---|
| Right tool: Qwen 5/27 → **27/27**, Llama 10/27 → **27/27** | Week 4 math: Qwen **73% → 30%** |
| Right arguments (Qwen): 5/27 → 18/27 | Fine-tuned Qwen calls a tool for every message, even off-topic |
| Answer time: 44.6 → 13.9 s per question | Instruction following: fine-tuned Llama never writes the `CEVAP:` line |

The models learned the short 2–4 sentence tutoring style of the data (Qwen: 2943 → 806 tokens per
answer) and stopped reasoning at length.

## 3. Tools

| Tool | What it does | Backed by |
|---|---|---|
| `konu_ara(sorgu)` | Looks up a topic in the course notes (27 topics); returns summary + formula | SQLite |
| `soru_getir(kategori, zorluk)` | Returns a practice question without its answer | SQLite (50 questions) |
| `ivp_coz(f, mertebe, x0, y0, [yp0], x_hedef)` | Solves a 1st/2nd-order initial value problem | SciPy `solve_ivp` |
| `cevap_kontrol(soru_id, cevap)` | Checks a numeric answer (0.1% tolerance) | SQLite |

The practice bank is the public NEXA-Bench demo set (`sorular/007Kutay.csv`). The hidden 153-question
Week 4 benchmark is **never** in the training data; `kontrol.py --bench` checks this.

## 4. Dataset

305 chats in OpenAI `messages` + `tools` format · [dataset card](https://huggingface.co/datasets/007Kutay/dd-asistan)

| Part | Chats | How it was made |
|---|---|---|
| Real-question set | 40 | Student messages are real questions (public video comments, no names). Assistant replies AI-drafted, math checked with SymPy |
| Synthetic | 265 | Written by Claude Opus 5.5 from scenario specs (`spec/`), real-question chats as style examples. Every tool result computed by the real tools |
| Human review | 64 (24%) | Labelled ok / duzeltildi / sil with `inceleme.py` |
| Split | 275 train / 30 test | Test = 20 real-question + 10 reviewed synthetic chats |

Chats with a tool call: 81%. `kontrol.py`: 0 errors (JSON, tool defined, argument schema, tool order,
duplicates, broken Turkish characters, benchmark leakage).

**Honest labelling:** every assistant turn is AI-written, so all chats are `kaynak: ai`; the 40 real
questions also carry `kullanici_mesaji: insan`. There is no fully hand-written golden set.

## 5. Fine-tuning

`colab/dd_asistan_finetune.ipynb` · free Colab T4 · Unsloth · 4-bit · LoRA r=16, alpha 16, attention +
MLP · 3 epochs · lr 2e-4 · batch 2 × 4 · max length 2048 · loss on assistant turns only · GGUF q4_k_m.

| Base model | Why |
|---|---|
| Qwen3-4B-Instruct-2507 | Small model with native tool calling; 73% on our Week 4 sample |
| Llama-3.2-3B-Instruct | Different family; 0% on Week 4 (loops), shows the effect on a weak base |

## 6. Results

### Tool-call test · 30 held-out chats, first step · [details](rapor/tool_testi.md)

| Model | Right tool | Right arguments* | Unneeded tool call |
|---|---|---|---|
| Qwen3-4B base | 5/27 | 5/27 | 0/3 |
| Qwen3-4B fine-tuned | **27/27** | **18/27** | 3/3 |
| Llama-3.2-3B base | 10/27 | 3/27 | 3/3 |
| Llama-3.2-3B fine-tuned | **27/27** | 12/27 | 1/3 |

\*Qwen: fair scoring with `tool_puanla.py` (SymPy for equations, "same note found" for search).
Llama: strict text match (detail file lost), a lower bound.

### Week 4 benchmark · same 30 questions · [details](rapor/benchmark_w4.md)

| Model | Accuracy | Format errors | Avg. tokens | Sec / question |
|---|---|---|---|---|
| Qwen3-4B base | **73.3%** | 5 | 2943 | 44.6 |
| Qwen3-4B fine-tuned | 30.0% | 7 | 806 | 13.9 |
| Llama-3.2-3B base | 0.0% | 28 | 6341 | 73.0 |
| Llama-3.2-3B fine-tuned | 0.0% | 30 | 680 | 9.9 |

Ollama on a laptop RTX 4060 (14 GB RAM), temperature 0, scored by code.

### Lessons

1. **Style is learned before knowledge.** 275 short replies made both models answer briefly and cost
   Qwen 43 points. Next: 1 epoch instead of 3, and mix in long step-by-step solutions.
2. **Imbalanced data → over-calling.** 81% of chats have a tool call; fine-tuned Qwen calls
   `konu_ara` even for "selam". More no-tool chats are needed (only 3 in test, so a signal, not proof).
3. **Calling ≠ finishing.** In the demo, fine-tuned Qwen picks the right tool but, given the result,
   keeps generating instead of answering. The demo therefore turns tools off for the second step.
4. **Packaging can fake a result.** The first fine-tuned Qwen run scored 0/30 with empty answers:
   Ollama gave the GGUF the wrong chat template. Rebuilding with the base model's template fixed it.

## 7. Full-stack demo

Browser chat → Python server (`app.py`, standard library only) → model in Ollama → real tools → answer.
Tool calls and results are shown in the chat; replies built from the tool result when the model
fails are marked `[şablon cevap]`.

| Message | Tool called | Result |
|---|---|---|
| Bernoulli denklemi nasıl çözülür? | `konu_ara("bernoulli")` | Correct method and formula · 5.9 s |
| orta zorlukta modelleme sorusu ver | `soru_getir(modelleme, 2)` | Cooling problem + hint · 5.8 s |
| y' = -2y + x, y(0)=1 ise y(1) kaç? | `ivp_coz(...)` | y(1) ≈ 0.4192 (correct) · 6.8 s |
| bugün maç kaç kaç bitti? | none | Refuses, but with a confused sentence |
| selam | `konu_ara("denklem sistemi")` | Over-calling, as in the test |

```powershell
ollama create dd-asistan-qwen -f ft.mf   # Modelfile with the base template, see rapor/benchmark_w4.md
python build_db.py
python app.py                            # http://localhost:8000
```

## 8. How to rebuild the data

```bash
pip install -r requirements.txt
python build_db.py              # dd.db: 27 topics + 50 practice questions
python kartlardan_uret.py       # 40 real-question chats → data/altin.jsonl
python sentetik_olustur.py      # 265 synthetic chats → data/sentetik.jsonl
python inceleme.py hazirla      # review sheet; then label ok / duzeltildi / sil
python inceleme.py uygula       # → data/sentetik_kontrollu.jsonl
python bol.py                   # → data/sohbetler.jsonl, train.jsonl, test.jsonl
python kontrol.py data/sohbetler.jsonl --rapor rapor/kontrol.md
```

## 9. Limitations

- No fully hand-written golden set; every assistant turn is AI-written.
- No Claude or closed GPT model in the comparison: the work was kept free (no paid API).
- Week 4 comparison uses 30 of 153 questions to fit local GPU time.
- Only 3 no-tool chats in the test set; Llama argument scores are strict matches only.

---

<a id="türkçe"></a>
# Türkçe

## 1. Proje nedir

Üniversite diferansiyel denklemler dersi için Türkçe bir çalışma asistanı. **Dört gerçek araçla**
(SQLite + SciPy) konu anlatıyor, alıştırma sorusu veriyor, öğrencinin cevabını kontrol ediyor ve
başlangıç değer problemlerini sayısal olarak çözüyor. Repoda tool-calling veri seti ve kontrolleri,
fine-tune notebook'u, ölçümler ve full stack demo var.

## 2. Ana bulgu

**Fine-tune işi öğretti, geri kalanı bozdu.**

| İyileşen | Kötüleşen |
|---|---|
| Doğru araç: Qwen 5/27 → **27/27**, Llama 10/27 → **27/27** | Week 4 matematik: Qwen **%73 → %30** |
| Doğru argüman (Qwen): 5/27 → 18/27 | FT Qwen alakasız mesajlarda bile araç çağırıyor |
| Cevap süresi: soru başına 44,6 → 13,9 sn | Talimat uyumu: FT Llama `CEVAP:` satırını hiç yazmıyor |

Modeller verideki 2–4 cümlelik kısa asistan üslubunu öğrendi (Qwen: cevap başına 2943 → 806 token)
ve uzun düşünmeyi bıraktı.

## 3. Araçlar

| Araç | Ne yapar | Arka plan |
|---|---|---|
| `konu_ara(sorgu)` | Ders notlarında (27 konu) arar; özet ve formül döndürür | SQLite |
| `soru_getir(kategori, zorluk)` | Cevapsız alıştırma sorusu getirir | SQLite (50 soru) |
| `ivp_coz(f, mertebe, x0, y0, [yp0], x_hedef)` | 1. ve 2. mertebe başlangıç değer problemini çözer | SciPy `solve_ivp` |
| `cevap_kontrol(soru_id, cevap)` | Sayısal cevabı kontrol eder (%0,1 tolerans) | SQLite |

Soru bankası NEXA-Bench'in açık demo seti (`sorular/007Kutay.csv`). Week 4'ün 153 soruluk gizli seti
eğitim verisinde **hiç yok**; `kontrol.py --bench` bunu kontrol ediyor.

## 4. Veri seti

305 sohbet, OpenAI `messages` + `tools` formatı · [veri seti kartı](https://huggingface.co/datasets/007Kutay/dd-asistan)

| Bölüm | Sohbet | Nasıl yapıldı |
|---|---|---|
| Gerçek soru seti | 40 | Öğrenci mesajları gerçek sorular (açık video yorumları, isimsiz). Asistan cevapları AI taslağı, matematik SymPy ile kontrol edildi |
| Sentetik | 265 | Claude Opus 5.5 ile senaryo dosyalarından (`spec/`) yazıldı, gerçek soru sohbetleri üslup örneği. Tüm araç sonuçları gerçek araçlardan |
| İnsan incelemesi | 64 (%24) | `inceleme.py` ile ok / duzeltildi / sil etiketlendi |
| Bölme | 275 eğitim / 30 test | Test = 20 gerçek soru + 10 incelenmiş sentetik sohbet |

Araç çağrısı olan sohbet oranı %81. `kontrol.py`: 0 hata (JSON, tanımlı araç, argüman şeması,
araç sırası, tekrar, bozuk Türkçe karakter, benchmark sızıntısı).

**Dürüst etiketleme:** asistan cevaplarının hepsi AI yazımı, bu yüzden bütün sohbetler `kaynak: ai`;
40 gerçek soruda ayrıca `kullanici_mesaji: insan` var. Tamamen elle yazılmış bir altın set yok.

## 5. Fine-tune

`colab/dd_asistan_finetune.ipynb` · ücretsiz Colab T4 · Unsloth · 4-bit · LoRA r=16, alpha 16,
attention + MLP · 3 epoch · lr 2e-4 · batch 2 × 4 · en fazla 2048 token · kayıp sadece asistan
cevaplarında · GGUF q4_k_m.

| Taban model | Neden |
|---|---|
| Qwen3-4B-Instruct-2507 | Doğal tool-calling desteği olan küçük model; Week 4 örnekleminde %73 |
| Llama-3.2-3B-Instruct | Farklı aile; Week 4'te %0 (döngü), zayıf bir tabanda etkiyi gösteriyor |

## 6. Sonuçlar

### Tool-call testi · 30 test sohbeti, ilk adım · [ayrıntı](rapor/tool_testi.md)

| Model | Doğru araç | Doğru argüman* | Gereksiz araç çağrısı |
|---|---|---|---|
| Qwen3-4B taban | 5/27 | 5/27 | 0/3 |
| Qwen3-4B fine-tune | **27/27** | **18/27** | 3/3 |
| Llama-3.2-3B taban | 10/27 | 3/27 | 3/3 |
| Llama-3.2-3B fine-tune | **27/27** | 12/27 | 1/3 |

\*Qwen: `tool_puanla.py` ile adil puanlama (denklemler SymPy ile, aramada "aynı notu buldu mu").
Llama: birebir metin eşleşmesi (detay dosyası kayboldu), alt sınır.

### Week 4 benchmark · aynı 30 soru · [ayrıntı](rapor/benchmark_w4.md)

| Model | Doğruluk | Format hatası | Ort. token | Sn / soru |
|---|---|---|---|---|
| Qwen3-4B taban | **%73,3** | 5 | 2943 | 44,6 |
| Qwen3-4B fine-tune | %30,0 | 7 | 806 | 13,9 |
| Llama-3.2-3B taban | %0,0 | 28 | 6341 | 73,0 |
| Llama-3.2-3B fine-tune | %0,0 | 30 | 680 | 9,9 |

Ollama, dizüstü RTX 4060 (14 GB RAM), temperature 0, puanlama kodla.

### Dersler

1. **Üslup bilgiden önce öğreniliyor.** 275 kısa cevap iki modeli de kısa cevaplamaya alıştırdı,
   Qwen 43 puan kaybetti. Sonraki deneme: 3 yerine 1 epoch ve uzun, adım adım çözümler eklemek.
2. **Dengesiz veri → aşırı araç çağırma.** Sohbetlerin %81'inde araç var; FT Qwen "selam"a bile
   `konu_ara` çağırıyor. Daha fazla araçsız sohbet gerekli (testte sadece 3 tane, kesin değil, işaret).
3. **Çağırmak ≠ bitirmek.** Demoda FT Qwen doğru aracı seçiyor ama sonucu alınca cevabı bitirmek
   yerine yazmaya devam ediyor. Bu yüzden demo ikinci adımda araçları kapatıyor.
4. **Paketleme sonucu sahteleyebilir.** İlk FT Qwen koşusu boş cevaplarla 0/30 aldı: Ollama GGUF'a
   yanlış sohbet şablonu vermişti. Taban modelin şablonuyla yeniden paketleyince düzeldi.

## 7. Full stack demo

Tarayıcı sohbet ekranı → Python sunucu (`app.py`, sadece standart kütüphane) → Ollama'daki model →
gerçek araçlar → cevap. Araç çağrıları ve sonuçları sohbette görünüyor; model başarısız olursa araç
sonucundan kurulan cevap `[şablon cevap]` diye işaretleniyor.

| Mesaj | Çağrılan araç | Sonuç |
|---|---|---|
| Bernoulli denklemi nasıl çözülür? | `konu_ara("bernoulli")` | Doğru yöntem ve formül · 5,9 sn |
| orta zorlukta modelleme sorusu ver | `soru_getir(modelleme, 2)` | Soğuma sorusu + ipucu · 5,8 sn |
| y' = -2y + x, y(0)=1 ise y(1) kaç? | `ivp_coz(...)` | y(1) ≈ 0,4192 (doğru) · 6,8 sn |
| bugün maç kaç kaç bitti? | yok | Reddediyor ama cümle karışık |
| selam | `konu_ara("denklem sistemi")` | Testteki aşırı araç çağırma |

```powershell
ollama create dd-asistan-qwen -f ft.mf   # taban şablonlu Modelfile, bkz. rapor/benchmark_w4.md
python build_db.py
python app.py                            # http://localhost:8000
```

## 8. Veriyi yeniden üretmek

Komutlar İngilizce bölümün 8. maddesindeki ile aynı.

## 9. Sınırlamalar

- Tamamen elle yazılmış altın set yok; asistan cevaplarının hepsi AI yazımı.
- Karşılaştırmada Claude ya da kapalı GPT modeli yok: çalışma tamamen ücretsiz tutuldu.
- Week 4 karşılaştırması zaman nedeniyle 153 sorunun 30'unda yapıldı.
- Testte sadece 3 araçsız sohbet var; Llama argüman skorları birebir eşleşme.

---

## License · Lisans

Code · Kod: MIT · Dataset · Veri: CC BY 4.0
