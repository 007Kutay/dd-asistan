"""Real tools of the differential-equations study assistant.

Every tool reads from the SQLite database (dd.db) or computes the answer with
SciPy/SymPy, so the tool results in the dataset are real outputs, not invented text.

    python build_db.py      # creates dd.db once
"""
import json
import random
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB = ROOT / "dd.db"

KATEGORILER = ["birinci_mertebe", "modelleme", "ikinci_mertebe"]

TOOLS = [
    {"type": "function", "function": {
        "name": "konu_ara",
        "description": "Ders notlarında bir konuyu ya da yöntemi arar; özet ve temel formülü döndürür.",
        "parameters": {"type": "object", "properties": {
            "sorgu": {"type": "string", "description": "Aranan konu, ör. 'integral çarpanı', 'Bernoulli'"}},
            "required": ["sorgu"]}}},
    {"type": "function", "function": {
        "name": "soru_getir",
        "description": "Soru bankasından istenen kategori ve zorlukta bir alıştırma sorusu getirir (cevapsız).",
        "parameters": {"type": "object", "properties": {
            "kategori": {"type": "string", "enum": KATEGORILER},
            "zorluk": {"type": "integer", "enum": [1, 2, 3]}},
            "required": ["kategori", "zorluk"]}}},
    {"type": "function", "function": {
        "name": "ivp_coz",
        "description": "Başlangıç değer problemini sayısal çözer ve y(x_hedef) değerini döndürür. "
                       "1. mertebe: y' = f(x, y). 2. mertebe: y'' = f(x, y, yp), yp = y'.",
        "parameters": {"type": "object", "properties": {
            "f": {"type": "string", "description": "Sağ taraf; x, y (ve 2. mertebede yp) cinsinden, ör. '-2*y + x'"},
            "mertebe": {"type": "integer", "enum": [1, 2]},
            "x0": {"type": "number"},
            "y0": {"type": "number"},
            "yp0": {"type": "number", "description": "Yalnız 2. mertebe için y'(x0)"},
            "x_hedef": {"type": "number"}},
            "required": ["f", "mertebe", "x0", "y0", "x_hedef"]}}},
    {"type": "function", "function": {
        "name": "cevap_kontrol",
        "description": "Öğrencinin soru bankasındaki bir soruya verdiği sayısal cevabı kontrol eder.",
        "parameters": {"type": "object", "properties": {
            "soru_id": {"type": "string", "description": "ör. '007-012'"},
            "cevap": {"type": "number"}},
            "required": ["soru_id", "cevap"]}}},
]
TOOL_NAMES = {t["function"]["name"] for t in TOOLS}


def _db():
    if not DB.exists():
        raise SystemExit("dd.db yok. Önce: python build_db.py")
    return sqlite3.connect(DB)


def konu_ara(sorgu: str):
    kelimeler = [k for k in sorgu.lower().replace("'", " ").split() if len(k) > 2]
    rows = _db().execute("SELECT id, baslik, anahtar, ozet, formul FROM konular").fetchall()
    puanli = []
    for r in rows:
        metin = (r[1] + " " + r[2]).lower()
        p = sum(k in metin for k in kelimeler)
        if p:
            puanli.append((p, r))
    puanli.sort(key=lambda t: -t[0])
    if not puanli:
        return {"bulunan": 0, "mesaj": "Bu konu ders notlarında yok."}
    return {"bulunan": len(puanli[:2]), "sonuclar": [
        {"baslik": r[1], "ozet": r[3], "formul": r[4]} for _, r in puanli[:2]]}


def soru_getir(kategori: str, zorluk: int, seed=None):
    rows = _db().execute("SELECT id, soru FROM sorular WHERE kategori=? AND zorluk=?",
                         (kategori, int(zorluk))).fetchall()
    if not rows:
        return {"hata": "Bu kategori ve zorlukta soru yok."}
    r = random.Random(seed).choice(rows)
    return {"soru_id": r[0], "soru": r[1]}


def ivp_coz(f: str, mertebe: int, x0: float, y0: float, x_hedef: float, yp0=None):
    import numpy as np
    import sympy as sp
    from scipy.integrate import solve_ivp

    x, y, yp = sp.symbols("x y yp")
    izinli = {"x": x, "y": y, "yp": yp, "e": sp.E, "pi": sp.pi, "exp": sp.exp, "sin": sp.sin,
              "cos": sp.cos, "tan": sp.tan, "log": sp.log, "ln": sp.log, "sqrt": sp.sqrt}
    try:
        ifade = sp.sympify(f.replace("^", "**"), locals=izinli)
    except Exception:
        return {"hata": f"f ifadesi okunamadı: {f}"}
    serbest = {s.name for s in ifade.free_symbols} - {"x", "y", "yp"}
    if serbest:
        return {"hata": f"Tanımsız değişken: {', '.join(sorted(serbest))}"}
    mertebe = int(mertebe)
    if mertebe == 1:
        g = sp.lambdify((x, y), ifade, "numpy")
        rhs, ic = (lambda t, u: [g(t, u[0])]), [y0]
    else:
        if yp0 is None:
            return {"hata": "2. mertebe için yp0 (y'(x0)) gerekli."}
        g = sp.lambdify((x, y, yp), ifade, "numpy")
        rhs, ic = (lambda t, u: [u[1], g(t, u[0], u[1])]), [y0, yp0]
    sol = solve_ivp(rhs, (x0, x_hedef), ic, rtol=1e-10, atol=1e-12, method="DOP853")
    if not sol.success or not np.isfinite(sol.y[0, -1]):
        return {"hata": "Çözüm bu aralıkta hesaplanamadı (tekillik olabilir)."}
    return {"x_hedef": x_hedef, "y": round(float(sol.y[0, -1]), 6)}


def cevap_kontrol(soru_id: str, cevap: float):
    r = _db().execute("SELECT dogru_cevap, tolerans FROM sorular WHERE id=?", (soru_id,)).fetchone()
    if not r:
        return {"hata": f"{soru_id} bulunamadı."}
    dogru, tol = float(r[0]), float(r[1])
    ok = abs(float(cevap) - dogru) <= tol * max(1.0, abs(dogru))
    return {"soru_id": soru_id, "dogru_mu": ok, "dogru_cevap": dogru}


FONKSIYONLAR = {"konu_ara": konu_ara, "soru_getir": soru_getir,
                "ivp_coz": ivp_coz, "cevap_kontrol": cevap_kontrol}


def calistir(ad: str, argumanlar: dict) -> str:
    """Runs a tool and returns its result as a JSON string (the 'tool' message content)."""
    return json.dumps(FONKSIYONLAR[ad](**argumanlar), ensure_ascii=False)
