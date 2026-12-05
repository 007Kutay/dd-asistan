"""Writes spec/8_uzun.json: step-by-step IVP solutions (v2 data, to keep long reasoning).

Each closed-form solution is checked against the real ivp_coz tool before it is written.
"""
import json
import math
import random

from tools import ivp_coz

R = random.Random(5)
GIRIS = ["Adım adım çözelim.", "Birlikte adım adım gidelim.", "Her adımı göstererek çözelim.", "Adımları tek tek yazıyorum."]


def s(v):
    t = f"{v:.4f}".rstrip("0").rstrip(".")
    return t.replace(".", ",")


specs = []

# A) y' + a y = b
for a, b, y0, xh in [(2, 4, 0, 1), (3, 6, 1, 0.5), (0.5, 1, 0, 2), (1, 5, 2, 1), (4, 8, 0, 0.25),
                     (2, -2, 3, 1), (1, -3, 0, 2), (0.2, 2, 5, 5)]:
    yd, C = b / a, y0 - b / a
    u = R.choice(["y' + {a}y = {b}, y(0) = {y0} için adım adım çözer misin? y({xh}) kaç?",
                  "y' + {a}y = {b} ve y(0) = {y0}. Çözümü adım adım göster, sonra y({xh})'i bul."]
                 ).format(a=s(a), b=s(b), y0=s(y0), xh=s(xh))
    a_txt = (f"{R.choice(GIRIS)}\n1) Denklem lineer: p(x) = {s(a)}, q(x) = {s(b)}. İntegral çarpanı μ = e^({s(a)}x).\n"
             f"2) İki tarafı μ ile çarpınca (μy)' = {s(b)}·e^({s(a)}x). İntegral alınca μy = {s(yd)}·e^({s(a)}x) + C.\n"
             f"3) Genel çözüm: y = {s(yd)} + C·e^(−{s(a)}x).\n"
             f"4) y(0) = {s(y0)} koyunca C = {s(C)}.\n"
             f"5) Özel çözüm: y = {s(yd)} + ({s(C)})·e^(−{s(a)}x).\n"
             "Araçla kontrol: y(" + s(xh) + ") ≈ {y}.")
    specs.append(({"tip": "ivp", "u": u, "f": f"-{a}*y + {b}", "m": 1, "x0": 0, "y0": y0, "xh": xh, "a": a_txt},
                  yd + C * math.exp(-a * xh)))

# B) y' = k y
for k, y0, xh in [(2, 1, 1), (-1, 4, 2), (0.5, 3, 2), (-3, 2, 0.5), (1.5, 1, 1), (-0.4, 10, 5)]:
    u = R.choice(["y' = {k}y, y(0) = {y0} ise y({xh}) kaç? Çözümü adım adım yaz.",
                  "y' = {k}y ve y(0) = {y0}. Ayırma yöntemiyle adım adım çöz, y({xh}) nedir?"]
                 ).format(k=s(k), y0=s(y0), xh=s(xh))
    a_txt = (f"{R.choice(GIRIS)}\n1) Denklem ayrılabilir: dy/y = {s(k)} dx.\n2) İntegral alınca ln|y| = {s(k)}x + C1.\n"
             f"3) y = C·e^({s(k)}x).\n4) y(0) = {s(y0)} olduğundan C = {s(y0)}.\n"
             f"5) Özel çözüm: y = {s(y0)}·e^({s(k)}x).\n"
             "Araçla kontrol: y(" + s(xh) + ") ≈ {y}.")
    specs.append(({"tip": "ivp", "u": u, "f": f"{k}*y", "m": 1, "x0": 0, "y0": y0, "xh": xh, "a": a_txt},
                  y0 * math.exp(k * xh)))

# C) y' + a y = c x
for a, c, y0, xh in [(1, 2, 0, 1), (2, 4, 1, 1), (1, -1, 2, 2), (0.5, 1, 0, 2), (3, 3, 0, 1), (1, 3, 1, 1.5)]:
    A, B = c / a, -c / a ** 2
    C = y0 - B
    u = R.choice(["y' + {a}y = {c}x, y(0) = {y0}. Belirsiz katsayılarla adım adım çöz, y({xh}) kaç?",
                  "y' + {a}y = {c}x denklemini y(0) = {y0} ile uzun yoldan çözer misin? x = {xh}'de değer?"]
                 ).format(a=s(a), c=s(c), y0=s(y0), xh=s(xh))
    a_txt = (f"{R.choice(GIRIS)}\n1) Homojen kısım: y' + {s(a)}y = 0 → y_h = C·e^(−{s(a)}x).\n"
             f"2) Sağ taraf 1. derece polinom, tahmin y_p = Ax + B. Yerine koyunca A + {s(a)}(Ax + B) = {s(c)}x.\n"
             f"3) Katsayılar: {s(a)}A = {s(c)} → A = {s(A)}; A + {s(a)}B = 0 → B = {s(B)}.\n"
             f"4) Genel çözüm: y = {s(A)}x + ({s(B)}) + C·e^(−{s(a)}x).\n"
             f"5) y(0) = {s(y0)} için C = {s(C)}.\n"
             "Araçla kontrol: y(" + s(xh) + ") ≈ {y}.")
    specs.append(({"tip": "ivp", "u": u, "f": f"-{a}*y + {c}*x", "m": 1, "x0": 0, "y0": y0, "xh": xh, "a": a_txt},
                  A * xh + B + C * math.exp(-a * xh)))

out = []
for spec, kapali in specs:
    sonuc = ivp_coz(spec["f"], spec["m"], spec["x0"], spec["y0"], spec["xh"], spec.get("yp0"))
    assert abs(sonuc["y"] - kapali) < 1e-4 * max(1, abs(kapali)), (spec["u"], sonuc, kapali)
    out.append(spec)
json.dump(out, open("spec/8_uzun.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(out), "uzun çözüm sohbeti, hepsi araçla doğrulandı")
