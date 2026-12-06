# Tool-call tests

## A. Held-out test set (30 chats, first assistant step)

27 chats expect a tool call, 3 expect a plain reply. Run in Colab (T4) with `colab/dd_asistan_finetune.ipynb`.

Qwen arguments are scored with `tool_puanla.py`: equations are compared with SymPy, and a `konu_ara`
query counts as correct when it returns the same top note as the reference query.
Llama arguments are strict text matches from the notebook (the detail file was lost), so they are a lower bound.

| Model | Right tool | Right arguments | Unneeded tool call |
|---|---|---|---|
| Qwen3-4B base | 5/27 | 5/27 | 0/3 |
| Qwen3-4B v1 | 27/27 | 18/27 | 3/3 |
| Qwen3-4B v2 | 27/27 | 15/27 | 3/3 |
| Llama-3.2-3B base | 10/27 | 3/27 | 3/3 |
| Llama-3.2-3B v1 | 27/27 | 12/27 | 1/3 |

By tool, Qwen v1 / v2: `konu_ara` arguments 10/19 and 7/19, `soru_getir` 5/5 and 5/5, `ivp_coz` 3/3 and 3/3.
v2 writes vaguer search queries ("tekrarlayan kuvvet", "tüm çarpım kuralı") that match no note.

Training time on a Tesla T4: Llama v1 14.1 min (3 epochs), Qwen v2 9.2 min (1 epoch).

## B. Over-calling test (`gereksiz_test.py`, 30 new messages, Ollama)

The held-out set has only 3 no-tool chats, so this test adds 15 messages that need no tool
(greetings, thanks, off-topic, homework requests) and 15 that need a specific tool. None of them are in the training data.

| Model | Unneeded tool call (15 no-tool messages) | Right tool (15 tool messages) |
|---|---|---|
| Qwen3-4B v1 | 15/15 | 15/15 |
| Qwen3-4B v2 | 13/15 | 15/15 |

v1 calls a tool for every message, including "merhaba" and "bana bir fıkra anlat".
v2 stops for 2 of 15 and keeps perfect tool choice. The problem is reduced, not solved.
