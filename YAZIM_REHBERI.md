# Altın set yazım rehberi (35 sohbet)

Bu sohbetleri **sen yazıyorsun**: kullanıcı ve asistan cümleleri senin. Tool sonuçlarını script gerçek araçtan alıyor.

## Başlat

```powershell
cd dd-asistan
pip install -r requirements.txt
python build_db.py
python sohbet_yaz.py
```

## Akış

1. `Kullanıcı>` satırına öğrenci gibi yaz (kısaltma, yazım hatası, gündelik dil serbest).
2. `Tool?` sorusunda asistan araç kullanacaksa numarasını seç, argümanları gir. Sonuç ekranda görünür.
3. `Asistan>` satırına sonuca dayanan cevabı yaz. Alt satır gerekiyorsa `\n` yaz.
4. Sohbete devam etmek için yeni bir `Kullanıcı>` satırı yaz. Bitirmek için boş Enter'a bas, sohbet kaydedilir.
5. `/geri` son turu siler, `/iptal` sohbeti atar.

## Dağılım (35 sohbet)

| Tür | Sayı | Fikir (cümleleri sen kur) |
|---|---|---|
| `konu_ara` | 8 | "integral çarpanı neydi", Bernoulli nasıl çözülür, tam denklem şartı, Cauchy-Euler, karakteristik denklemde kompleks kök |
| `soru_getir` | 6 | "orta zorlukta modelleme sorusu ver", "kolay 2. mertebe" |
| `soru_getir` + `cevap_kontrol` | 5 | Soru al, kullanıcı bir cevap yazsın (bazısı yanlış), kontrol et, yanlışsa ipucu ver |
| `ivp_coz` | 7 | Kendi el notlarındaki denklemlerden; 2'si 2. mertebe olsun (yp0 ile) |
| `ivp_coz` hata durumu | 2 | Tanımsız harf (`k*y`) ya da tekillik; asistan kullanıcıdan eksik bilgiyi istesin |
| Selamlaşma / teşekkür | 2 | Tool yok |
| Kapsam dışı ret | 3 | Futbol, yemek tarifi, başka ders; kibar ret ve DD'ye yönlendirme. Tool yok |
| "Ödevimi çöz" | 2 | Cevabı direkt verme, yöntemi göster, denemesini iste. Tool yok |

Bu dağılımla tool kullanan sohbet oranı yaklaşık %80 olur (hedef ≥ %40).

## Kurallar

- Week 4 gizli setinin 153 sorusundan hiçbirini kullanma. `kontrol.py --bench` bunu yakalar.
- Kişisel bilgi (isim, okul numarası) yazma.
- Asistan sayısal sonucu araç sonucundan söylesin, kafadan uydurmasın.
- Her 10 sohbette bir `python kontrol.py data/altin.jsonl` çalıştır.
