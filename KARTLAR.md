# 40 sohbet kartı · altın set

Her kart için:
1. `Kullanıcı>` satırına **Mesaj**'ı yapıştır. İstersen kendine göre değiştir.
2. `Tool?` satırına `1` yaz, `sorgu:` satırına **Sorgu**'yu yaz. `-` yazan kartta tool yok, direkt Enter'a bas.
3. Araç sonucu gelince `Tool?` satırında boş Enter'a bas.
4. `Asistan>` satırına **Cevapta olsun** maddelerini **kendi cümlelerinle**, tek satırda, 2–4 cümle olarak yaz. Maddeleri kopyalama.
5. Boş Enter'a bas, sohbet kaydedilir.

Matematiksel ifadeleri sympy ile kontrol ettim.

---

**K01** · Mesaj: `Hem x'e hem y'ye bağlı integral çarpanı nasıl bulunuyor? Bazı kaynaklarda 3. durum diye geçiyor.`
Sorgu: `integral çarpanı tam olmayan`
Cevapta olsun: önce (M_y − N_x)/N sadece x'e bağlı mı bak → μ(x); olmazsa (N_x − M_y)/M sadece y'ye bağlı mı → μ(y) · ikisi de olmazsa μ(x,y) için genel bir formül yok · μ = xᵐyⁿ ya da μ(xy) dene, çarpıp tamlık şartından m ve n'yi bul

**K02** · Mesaj: `x üzeri -4'ü karşıya atarken niye eksi gitti?`
Sorgu: `-` (tool yok)
Cevapta olsun: hangi denklem olduğunu görmeden kesin bir şey söyleyemezsin, denklemi yazmasını iste · genel kural: bir tarafı x⁻⁴ ile çarpan terim karşıya bölü olarak geçer, x⁻⁴'e bölmek x⁴ ile çarpmak demektir; üssün işareti bu yüzden değişir

**K03** · Mesaj: `Riccati'de bizde y=y1+1/v dönüşümü kullanılıyor ve sonunda integral çarpanı çıkıyor. Başka bir yerde y=y1+v ile çözülmüş, ikisi de olur mu?`
Sorgu: `riccati`
Cevapta olsun: ikisi de doğru · y = y1 + v → v için Bernoulli (n = 2) çıkar, onu da bir dönüşümle lineere çevirirsin · y = y1 + 1/v bu iki adımı tek adımda yapar, direkt lineer gelir · sonuçlar aynı

**K04** · Mesaj: `Çözümleri y1(x)=x, y2(x)=sinx olan sabit katsayılı lineer homojen denklem nasıl elde edilir?`
Sorgu: `çözümleri verilen denklemi bul`
Cevapta olsun: x çözümü için r = 0 çift katlı olmalı (1 ve x) · sin x için ±i kökleri gerekir · kökler 0, 0, i, −i → r²(r² + 1) = r⁴ + r² · denklem y'''' + y'' = 0 · bu yüzden en az 4. mertebe olmak zorunda

**K05** · Mesaj: `hocam y'''' olduğunda r üzeri ne diyecez`
Sorgu: `yüksek mertebe`
Cevapta olsun: türevin mertebesi kadar üs: y'''' → r⁴, y''' → r³ · 4 kök bulunur, her kök bir çözüm verir · katlı kökte x ile çarpılan ek çözümler gelir

**K06** · Mesaj: `Lagrange yönteminde u1'i alırken y2'yi, u2'yi alırken y1'i kullanıyoruz. 3. mertebede u1, u2, u3 olunca integraller nasıl olur, u3'ün formülü ne?`
Sorgu: `lagrange u3`
Cevapta olsun: genel formül uk' = W_k·g / W · W_k: Wronskian'da k. sütunu (0, 0, 1) yapıp determinant al · 3. mertebede u3' = (y1y2' − y1'y2)·g / W · g standart formdaki sağ taraf

**K07** · Mesaj: `Bizim hoca x=e^t ve t=lnx kullanarak işlem yapıyor, başka yerde y=x^r ile çözülüyor. Bağlantısını kuramadım.`
Sorgu: `x=e^t`
Cevapta olsun: iki yol aynı şey · x = e^t koyunca denklem t'ye göre sabit katsayılı olur ve e^{rt} = x^r · iki yol aynı karakteristik denklemi verir · sonunda t = ln x geri konur, örneğin t e^{rt} → x^r ln x

**K08** · Mesaj: `Parametrelerin değişiminde x² ile bölüp standart formata getirmemiz gerekmez mi? O zaman f(x) x² değil 1 oluyor.`
Sorgu: `parametrelerin değişimi standart form`
Cevapta olsun: evet, haklı · formüller y'' katsayısı 1 iken geçerli · g(x) bölmeden sonraki sağ taraf · x² y'' + … = x² ise x²'ye bölünce g = 1

**K09** · Mesaj: `xy''-(x+3)y'+3y=0, y1=x+3 verilmiş. Mertebe düşürmeyle çözemedim, v'li terimler birbirini götürmüyor, türevleri defalarca kontrol ettim.`
Sorgu: `mertebe düşürme`
Cevapta olsun: önce y1'i denklemde yerine koy · x + 3 koyunca 0 değil 2x + 6 çıkıyor, yani y1 çözüm değil · türevlerinde hata yok, sorun soruda · eˣ gerçekten çözüm (dene), y = v·eˣ ile tekrar denemesini öner
Yapma: ikinci çözümü (x³ + 3x² + 6x + 6) direkt verme

**K10** · Mesaj: `Karmaşık kökler çift katlı çıkarsa ne oluyor? (r²+1)²=0 gibi, i, -i, i, -i. Reel köklerdeki gibi x çarpanı mı geliyor?`
Sorgu: `kompleks katlı kök`
Cevapta olsun: evet, aynı mantık · cos x, sin x, x cos x, x sin x · y = (C1 + C2x)cos x + (C3 + C4x)sin x

**K11** · Mesaj: `Sabit katsayılı denklemde sağ taraf 1/(1+e^x) ise hangi yöntemi kullanmam gerekiyor?`
Sorgu: `parametrelerin değişimi`
Cevapta olsun: belirsiz katsayılar sadece polinom, üstel, sin/cos ve çarpımları için · 1/(1 + eˣ) bunlardan değil · parametrelerin değişimi kullanılır

**K12** · Mesaj: `t'nin Laplace dönüşümü 1/s² olmalı değil mi?`
Sorgu: `laplace`
Cevapta olsun: evet, L{t} = 1/s² · genel kural L{tⁿ} = n!/s^{n+1}

**K13** · Mesaj: `x'+y'-2x-4y=e^t ve x'+y'-y=e^4t gibi bir sistemi nasıl matrise çeviririz, çözüm mantığı ne?`
Sorgu: `denklem sistemi`
Cevapta olsun: X' = AX + F için her denklemde tek türev yalnız kalmalı · burada iki denklemde de x' + y' var, direkt matris yazılamaz · denklemleri çıkarınca türev gidiyor ve x ile y arasında cebirsel bir ilişki kalıyor · x'i y cinsinden yazıp tek değişkenli denkleme indir (yok etme)

**K14** · Mesaj: `y=x^r değişimiyle her soru çıkıyor gibi. Parametrelerin değişimine geçmeden y=x^r ile özel çözümü de bulabilir miyiz, her soruda doğru sonucu verir mi?`
Sorgu: `cauchy euler`
Cevapta olsun: y = x^r sadece Cauchy–Euler denklemlerinin homojen kısmında çalışır, her denklemde değil · özel çözüm için önce homojen çözümleri x^r ile bul, sonra parametrelerin değişimini kullan · standart forma getirmeyi unutma

**K15** · Mesaj: `W1, W2 ve W3'ü hesaplarken yaptığımız yöntemin Cramer kuralıyla bir alakası var mı?`
Sorgu: `lagrange cramer`
Cevapta olsun: evet, tam olarak Cramer kuralı · u1', u2', u3' bilinmeyenleri için Wronskian matrisli lineer sistem kuruluyor · sağ taraf (0, 0, g) · W_k = o sütun sağ tarafla değiştirilmiş determinant

**K16** · Mesaj: `y''-y=e^-x sorusunda karşıda e varsa Ae^-x dene diyordunuz ama olmadı, neden?`
Sorgu: `belirsiz katsayılar`
Cevapta olsun: homojen çözüm C1eˣ + C2e⁻ˣ, e⁻ˣ zaten içinde · o yüzden Ae⁻ˣ koyunca sıfır çıkar · x ile çarp: y_p = Axe⁻ˣ · A'yı kendisinin bulmasını iste (sonuç A = −1/2, söyleme)

**K17** · Mesaj: `Q(x)=2xe^3x olursa, yani polinom ve e'li ifade çarpım halindeyken ne yapmamız gerekiyor?`
Sorgu: `belirsiz katsayılar`
Cevapta olsun: tahmin (Ax + B)e^{3x} · polinomun derecesi kadar tam polinom yaz (x varsa Ax + B) · e^{3x} homojende varsa x ile çarp

**K18** · Mesaj: `e^2x secx gibi bir sağ taraf olursa ne yapacağız?`
Sorgu: `parametrelerin değişimi`
Cevapta olsun: sec x belirsiz katsayıların listesinde yok · parametrelerin değişimi · önce homojen çözüm, sonra W ve u1', u2'

**K19** · Mesaj: `t² dirac(t-2) olsa, yani dirac'ın başka bir fonksiyonla çarpılması sonucu değiştirir mi?`
Sorgu: `laplace dirac`
Cevapta olsun: değiştirir · L{f(t)δ(t − a)} = f(a)e^{−as} · delta yalnız t = 2'deki değeri alır · t² için 4e^{−2s}

**K20** · Mesaj: `Seri çözümde y2 için verilen metot r1-r2 tam sayı olmadığında geçerli değil mi? Bir de y1 ve y2 lineer bağımsız olmak zorunda değil mi?`
Sorgu: `frobenius`
Cevapta olsun: evet, r1 − r2 tam sayı değilse iki kök iki bağımsız seri verir · tam sayıysa ikinci çözümde ln x terimi gelebilir · evet bağımsız olmaları şart, Wronskian ≠ 0 ile kontrol edilir

**K21** · Mesaj: `c1 ile c2'nin ne olduğunu açıklar mısınız?`
Sorgu: `genel çözüm sabit`
Cevapta olsun: keyfi sabitler · genel çözüm bütün çözüm ailesini gösterir · 2. mertebede 2 sabit olur · başlangıç koşullarıyla (y(0), y'(0)) belirlenir

**K22** · Mesaj: `Seri çözümde r=-1 için katsayıları bulurken a3=sayı/0 tanımsız geliyor. Böyle bir durumda ne oluyor?`
Sorgu: `frobenius`
Cevapta olsun: bu, r1 − r2'nin tam sayı olduğu durum · denklem 0·a_N = c biçimine geliyor · c = 0 ise a_N keyfi, ikinci seri yine çıkar · c ≠ 0 ise o kökle seri yok, ikinci çözüm ln x'li

**K23** · Mesaj: `x1'=x2, x2'=x3, x3'=7-(x2)²+x1 sisteminde A matrisini [0 1 0; 0 0 1; 1 -1 0] diye yazabilir miyiz?`
Sorgu: `lineer olmayan sistem`
Cevapta olsun: hayır · x2² terimi lineer değil, A matrisi sadece lineer sistemler için · −x2²'yi −1·x2 diye yazmak yanlış · gerekirse denge noktası etrafında Jakobiyen ile lineerleştirilir

**K24** · Mesaj: `Sistemleri sadece yok etme yöntemiyle mi çözdünüz? Diferansiyel operatörlerle çözüm de varmış, homojen olmayanlar nasıl oluyor?`
Sorgu: `denklem sistemi operatör`
Cevapta olsun: D = d/dt ile sistemi cebirsel sistem gibi yaz · bir değişkeni yok et → tek değişkenli yüksek mertebe denklem · homojen olmayanda yöntem aynı, ayrıca özel çözüm bulunur

**K25** · Mesaj: `Sınavda bu tarz sorularda Laplace kullanın diye belirtilir mi?`
Sorgu: `laplace`
Cevapta olsun: genelde belirtilir, ama kendin de seçebilirsin · başlangıç koşulu verilmiş, sağ tarafında basamak, delta ya da parçalı fonksiyon olan sorularda Laplace en rahat yol

**K26** · Mesaj: `r çift kök olsaydı, mesela r=3, r=3, x'in çözümü x=c1e^3t+c2te^3t mi olacak?`
Sorgu: `çift kök`
Cevapta olsun: evet, doğru · x(t) = (C1 + C2t)e^{3t} · ikinci çözümdeki t çarpanı bağımsızlığı sağlıyor

**K27** · Mesaj: `Sistemde eşitliğin karşısında x-2y+cost olsaydı, cost çözüm yöntemini değiştirir miydi?`
Sorgu: `denklem sistemi`
Cevapta olsun: yöntem aynı, sistem homojen olmayan olur · homojen kısmı aynı şekilde çöz · cos t için özel çözüm: A cos t + B sin t (vektör katsayılarla) ya da parametrelerin değişimi

**K28** · Mesaj: `Sınavda 3. dereceden, ikinci türevin olmadığı bir Cauchy-Euler geldi. y''nün katsayısını 0 mı alacağız?`
Sorgu: `cauchy euler üçüncü mertebe`
Cevapta olsun: evet, olmayan terimin katsayısı 0 · y''' → r(r − 1)(r − 2) · örnek: x³y''' + xy' − y = 0 → (r − 1)³ = 0 → y = x(C1 + C2 ln x + C3 ln²x)

**K29** · Mesaj: `y''+2y'+y=4e^-x lnx sorusunda belirsiz katsayılarda özel çözüm ne olmalı? lnx'in özel çözümü nasıl oluyor?`
Sorgu: `parametrelerin değişimi`
Cevapta olsun: ln x belirsiz katsayıların listesinde yok, bu yöntemle olmaz · parametrelerin değişimi · homojen çözüm (C1 + C2x)e⁻ˣ · kontrol için: y_p = e⁻ˣ(2x² ln x − 3x²)

**K30** · Mesaj: `Konvolüsyonda f(t) ve g(t)'nin yerini değiştirirsek, f(t)=t, g(t)=1 alırsak sonuç değişir mi?`
Sorgu: `konvolüsyon`
Cevapta olsun: değişmez, konvolüsyon değişmeli: f*g = g*f · örnekte iki yoldan da t²/2 çıkar · Laplace tarafında F(s)G(s), çarpım zaten değişmeli

**K31** · Mesaj: `xy'''-y''=0 gibi sorular nasıl çözülür? e üzeri mx yapınca x çarpanı geliyor, sadeleşmiyor.`
Sorgu: `mertebe düşürme`
Cevapta olsun: sabit katsayılı değil, e^{mx} çalışmaz · y yok → w = y'' koy: xw' − w = 0 → w = Cx · iki kez integral: y = C1x³ + C2x + C3

**K32** · Mesaj: `Derste direkt e üssü x'in yutanı D-1'dir diye çözüm yapıyoruz. Bunları nasıl buluyoruz, hangi konuya çalışmalıyım?`
Sorgu: `yok edici operatör`
Cevapta olsun: konu adı yok edici (annihilator) operatör · (D − a)e^{ax} = 0, o yüzden eˣ için D − 1 · x^k e^{ax} için (D − a)^{k+1}, sin bx ve cos bx için D² + b²

**K33** · Mesaj: `y=e^mx yazmak yerine y=1, y'=r, y''=r² diye yapsam sorun olur mu?`
Sorgu: `sabit katsayılı kısayol`
Cevapta olsun: karakteristik denklemi yazmak için bu kısayol çalışır · ama sadece sabit katsayılı denklemlerde · gerekçesi y = e^{rx} koyup e^{rx}'i sadeleştirmek

**K34** · Mesaj: `y''-2y'+y=x·e^x·lnx denklemini nasıl çözmeliyim?`
Sorgu: `parametrelerin değişimi`
Cevapta olsun: ln x var → parametrelerin değişimi · homojen (C1 + C2x)eˣ, W = e^{2x} · u1' = −x² ln x, u2' = x ln x (kısmi integrasyon) · kontrol için: y_p = eˣ(x³ ln x / 6 − 5x³/36)

**K35** · Mesaj: `g(x)'te 4e^2x var. Bu 4 sayısını neden Yp'ye eklemedik?`
Sorgu: `belirsiz katsayılar`
Cevapta olsun: tahminde sadece fonksiyonun biçimi önemli · Ae^{2x}'teki A zaten bilinmeyen, 4 onun içinde kayboluyor · A'yı bulunca 4'ün etkisi kendiliğinden geliyor

**K36** · Mesaj: `(Ax+B)·e^4x·x² ifadesinde x²'yi polinoma dağıtıp (Ax³+Bx²)e^4x diye türev alsak yanlış mı yaparız?`
Sorgu: `belirsiz katsayılar`
Cevapta olsun: yanlış değil, iki ifade aynı · türevi hangisiyle almak kolaysa onu kullan

**K37** · Mesaj: `Ax+B'yi x² ile mi x ile mi çarpacağımızı nasıl anlıyoruz? Sonuçta lineer bağımlılıktan kurtulmuş olmuyor muyuz?`
Sorgu: `belirsiz katsayılar`
Cevapta olsun: kural: x^k, k = ilgili kökün katlılığı · r = 4 tek katlıysa x, çift katlıysa x² · kontrol: tahmindeki hiçbir terim homojen çözümde olmamalı

**K38** · Mesaj: `g(x)=2/3·x·e^5x ise özel çözüm (Ax+B)e^5x mi olacak yoksa (Ax+B)·2/3·e^5x mi?`
Sorgu: `belirsiz katsayılar`
Cevapta olsun: (Ax + B)e^{5x} yeterli · 2/3 A ve B'nin içine giriyor · ikisini de yazmak yanlış değil, ama gereksiz

**K39** · Mesaj: `e^5x homojen çözümde de olsaydı sadece x ile mi çarpacaktık, başka bir şey eklemeden?`
Sorgu: `belirsiz katsayılar`
Cevapta olsun: evet, 5 tek katlı kökse sadece x ile çarp: (Ax + B)xe^{5x} · polinom kısmı aynı kalır · çift katlıysa x²

**K40** · Mesaj: `xy''+y'=2x nasıl çözülür?`
Sorgu: `mertebe düşürme`
Cevapta olsun: y yok → w = y' · xw' + w = 2x, sol taraf (xw)' · xw = x² + C1 → w = x + C1/x · y = x²/2 + C1 ln x + C2
Yapma: son sonucu söyleme, w adımında bırakıp devam etmesini iste
