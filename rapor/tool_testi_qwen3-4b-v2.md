# Tool-call testi · qwen3-4b-v2

30 test sohbeti, ilk asistan adımı. Argümanlar adil karşılaştırıldı (SymPy, konu_ara için aynı nota ulaşma).

| Aşama | Doğru tool | Doğru argüman | Gereksiz tool (araçsız sohbetlerde) | Format hatası |
|---|---|---|---|---|
| Taban | 5/27 | 5/27 | 0/3 | 1 |
| Fine-tune | 27/27 | 15/27 | 3/3 | 0 |

## Tool bazında (doğru tool / doğru argüman / toplam)

- Taban: konu_ara 1/1/19, soru_getir 4/4/5, ivp_coz 0/0/3
- Fine-tune: konu_ara 19/7/19, soru_getir 5/5/5, ivp_coz 3/3/3
