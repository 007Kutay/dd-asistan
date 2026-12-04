# Tool-call test · 30 held-out chats (first assistant step)

27 chats expect a tool call, 3 expect a plain reply. Run in Colab (T4) with the notebook in `colab/`.

## Notebook scoring (strict: arguments must match as text)

| Model | Right tool | Right arguments | Unneeded tool call | Format errors | Sec / reply |
|---|---|---|---|---|---|
| Qwen3-4B base | 5/27 | 4/27 | 0/3 | 0 | – |
| Qwen3-4B fine-tuned | **27/27** | 11/27 | **3/3** | 0 | – |
| Llama-3.2-3B base | 10/27 | 3/27 | 3/3 | 0 | 1.69 |
| Llama-3.2-3B fine-tuned | **27/27** | 12/27 | 1/3 | 0 | 1.20 |

Llama fine-tune: 14.1 min on a Tesla T4 (LoRA r=16, 3 epochs, lr 2e-4, 4-bit).

## Fair scoring for Qwen (`tool_puanla.py`)

String matching is too strict: `8*x - 4*y` and `-4*y + 8*x` are the same function, and
`konu_ara` takes free text. Re-scored with SymPy for `f` and "same top note found" for `konu_ara`:

| Qwen3-4B | Right tool | Right arguments | Unneeded tool call |
|---|---|---|---|
| Base | 5/27 | 5/27 | 0/3 |
| Fine-tuned | **27/27** | **18/27** | 3/3 |

By tool (fine-tuned): `konu_ara` 19/19 tool · 10/19 args, `soru_getir` 5/5 · 5/5, `ivp_coz` 3/3 · 3/3.
The Llama detail file was lost when the Colab session ended, so Llama has only strict scores.

## What changed

- Tool choice went to 27/27 for both models. Base Qwen answered topic questions from memory in long
  essays and called `konu_ara` for numeric problems instead of `ivp_coz`.
- Fine-tuned Qwen calls a tool for **every** message, even "sevgilim beni terk etti" →
  `konu_ara("denklem")`. 81% of the training chats contain a tool call, so the model learned
  "always start with a tool". Llama went the other way (3/3 → 1/3). Only 3 test chats, so this is a signal, not proof.
- Wrong `konu_ara` arguments are mostly too-general queries ("euler", "lineer denklem").
