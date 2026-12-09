"""Referenzrechnung zum Power-BI-Modell "Auszahlplan oder Leibrente".

Rechnet bewusst anders als die DAX-Measures: Alle Zahlungen und das Depot werden
Monat für Monat fortgeschrieben, ohne geschlossene Formeln.

Aufruf:  python referenzrechnung.py
Daten:   ../Daten/12621-0001_de_flat.csv (Destatis), ../Daten/dav_2004_r.csv (DAV 2004 R)
"""
import csv
import math
import os

HIER = os.path.dirname(os.path.abspath(__file__))
DATEN = os.path.join(HIER, "..", "Daten")

# Feste Annahmen (im Power-BI-Modell gleichnamige Measures)
RENTENBEGINN = 2027        # Kalenderjahr des Auszahlungsbeginns
TAFELJAHR = 2024           # mittleres Jahr der Sterbetafel 2023/2025
RECHNUNGSZINS = 0.01       # Höchstrechnungszins
RENTENKOSTEN = 0.015       # Verwaltungskosten je Rentenzahlung
MAENNERANTEIL = 0.5        # Mischung der Unisex-Kalkulation
NEUFESTLEGUNG = 3          # Jahre zwischen zwei Neufestlegungen der Rate
EINBRUCH = 0.30            # Kursverlust in den Pfaden mit Einbruch
ENDALTER = 121             # q(121) = 1, letzte mögliche Zahlung im Alter 121
T1, T2 = 10, 15            # Übergang vom Start- zum Zieltrend, DAV 2004 R 2. Ordnung

GRUNDFALL = dict(x=65, z=85, K=100000, s=0.0, iP=0.025, pfad="Konstant", iR=0.025,
                 h=1.0, g=0, infl=0.02, disk=0.025, basis="Bevölkerung")


def lade_destatis():
    q, e100 = {}, {}
    with open(os.path.join(DATEN, "12621-0001_de_flat.csv"), encoding="utf-8-sig") as f:
        for r in csv.DictReader(f, delimiter=";"):
            if r["time"] != "2023-P2Y":
                continue
            g = {"männlich": "Mann", "weiblich": "Frau"}[r["2_variable_attribute_label"]]
            a = int(r["3_variable_attribute_label"].split()[0])
            wert = float(r["value"].replace(",", "."))
            if r["value_variable_label"].startswith("Sterbewahrscheinlichkeit"):
                q[g, a] = wert
            elif r["value_variable_label"].startswith("Durchschnittliche Lebenserwartung") and a == 100:
                e100[g] = wert
    return q, e100


def steigung(q100, e100):
    """Logistische Fortschreibung ab 101: Steigung b so, dass e(100) der Tafel entspricht."""
    lg = math.log(q100 / (1 - q100))

    def e(b):
        p, summe = 1.0, 0.5
        for j in range(21):
            p *= 1 - 1 / (1 + math.exp(-(lg + b * j)))
            summe += p
        return summe
    lo, hi = -0.5, 2.0
    for _ in range(100):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if e(m) > e100 else (lo, m)
    return round(lo, 6)


Q, E100 = lade_destatis()
B = {g: steigung(Q[g, 100], E100[g]) for g in ("Frau", "Mann")}
for _g in ("Frau", "Mann"):
    _lg = math.log(Q[_g, 100] / (1 - Q[_g, 100]))
    for _j in range(1, 21):
        Q[_g, 100 + _j] = 1 / (1 + math.exp(-(_lg + B[_g] * _j)))
    Q[_g, ENDALTER] = 1.0

DAV = {}
with open(os.path.join(DATEN, "dav_2004_r.csv"), encoding="utf-8") as _f:
    for _r in csv.DictReader(_f, delimiter=";"):
        DAV[_r["Geschlecht"], int(_r["Alter"])] = [float(_r[k]) for k in list(_r)[2:]]


def sterbewkt(basis, g, alter, jahr, s):
    if alter >= ENDALTER:
        return 1.0
    if basis == "Bevölkerung":
        return Q[g, alter] * (1 - s) ** (jahr - TAFELJAHR)
    q1, f1, q2, start, ziel = DAV[g, alter]
    if basis == "DAV 1. Ordnung":
        return q1 * math.exp(-f1 * (jahr - 1999))
    uebergang = T1 * start + (T2 - T1) * (start + ziel) / 2
    return q2 * math.exp(-uebergang - ziel * (jahr - 1999 - T2))


def ueberleben(basis, g, x, s):
    """Überlebenswahrscheinlichkeit zu jedem Monat; Todesfälle im Altersjahr gleichverteilt."""
    S, p = [], 1.0
    for a in range(x, ENDALTER + 1):
        q = sterbewkt(basis, g, a, RENTENBEGINN + a - x, s)
        S += [p * (1 - m / 12 * q) for m in range(12)]
        p *= 1 - q
    return S + [0.0]


def rentenbarwert(S, g):
    v = (1 / (1 + RECHNUNGSZINS)) ** (1 / 12)
    return sum(v ** m * (1.0 if m < 12 * g else S[m]) for m in range(len(S))) / 12


def renditen(i, n, pfad):
    if pfad == "Konstant":
        return [i] * n
    rest = ((1 + i) ** n / (1 - EINBRUCH)) ** (1 / (n - 1)) - 1
    r = [rest] * n
    r[0 if pfad == "Einbruch zu Beginn" else n - 5] = -EINBRUCH   # spät: fünf Jahre vor Planende
    return r


def auszahlplan(K, n, r, h):
    """Monatsraten und Depotwert jeweils unmittelbar vor der nächsten Rate.
    Reicht das Depot am Ende nicht mehr für eine volle Rate, wird nur der Rest gezahlt."""
    C, rate, raten, depot, regulaer = K, 0.0, [], [K], []
    for m in range(12 * n):
        if m % (12 * NEUFESTLEGUNG) == 0:
            rate = h * C / (12 * n - m)
            regulaer.append(rate)
        zahlung = min(rate, C)
        C = (C - zahlung) * (1 + r[m // 12]) ** (1 / 12)
        raten.append(zahlung)
        depot.append(C)
    return raten, depot, regulaer


def rechne(**abweichung):
    a = {**GRUNDFALL, **abweichung}
    x, z, n = a["x"], a["z"], a["z"] - a["x"]
    monate = 12 * (ENDALTER + 1 - x)
    o = {}
    S = {g: ueberleben(a["basis"], g, x, a["s"]) for g in ("Frau", "Mann")}
    S["Paar"] = [1 - (1 - f) * (1 - m) for f, m in zip(S["Frau"], S["Mann"])]
    for p in S:
        o["Überleben", p] = S[p][12 * n]
    o["ä Mann"], o["ä Frau"] = (rentenbarwert(ueberleben("DAV 1. Ordnung", g, x, 0), a["g"]) for g in ("Mann", "Frau"))
    o["ä Unisex"] = MAENNERANTEIL * o["ä Mann"] + (1 - MAENNERANTEIL) * o["ä Frau"]
    R = a["K"] / (12 * o["ä Unisex"] * (1 + RENTENKOSTEN))
    dyn = max(0.0, (1 + a["iR"]) / (1 + RECHNUNGSZINS) - 1)
    rente = [R * (1 + dyn) ** (m // 12) for m in range(monate)]
    garant = [R] * monate
    raten, depot, regulaer = auszahlplan(a["K"], n, renditen(a["iP"], n, a["pfad"]), a["h"])
    plan = raten + [0.0] * (monate - len(raten))
    o.update({"Garantierente": R, "Rente Planende": rente[12 * n], "Erste Rate": raten[0], "Letzte Rate": regulaer[-1],
              "Niedrigste Rate": min(regulaer), "Restkapital": depot[-1], "Summe Plan": sum(raten) + depot[-1],
              "Depot": depot[::12], "Raten": raten[::12]})
    o["Garantierente real"] = R / (1 + a["infl"]) ** n
    # Break-even an Geburtstagen: erste und dauerhafte Überschreitung
    for name, zahl in (("", rente), (" garantiert", garant)):
        cr = cp = 0.0
        d = {}
        for m in range(monate):
            if m % 12 == 0 and m:
                d[x + m // 12] = cr - cp - (depot[-1] if m >= 12 * n else 0)
            cr += zahl[m]
            cp += plan[m]
        o["Break-even erstmals" + name] = next((k for k in sorted(d) if d[k] >= -1e-6), None)
        b = None
        for k in sorted(d, reverse=True):
            if d[k] < -1e-6:
                break
            b = k
        o["Break-even" + name] = b
    # Erwartete Barwerte
    w = (1 / (1 + a["disk"])) ** (1 / 12)
    for g in ("Frau", "Mann"):
        s = S[g]
        o["BW Plan Leistung", g] = sum(w ** m * s[m] * raten[m] for m in range(12 * n)) + w ** (12 * n) * s[12 * n] * depot[-1]
        o["BW Plan Nachlass", g] = sum(w ** (m + 1) * (s[m] - s[m + 1]) * depot[m + 1] for m in range(12 * n))
        o["BW Rente Leistung", g] = sum(w ** m * s[m] * rente[m] for m in range(monate))
        o["BW Garantie Leistung", g] = sum(w ** m * s[m] * garant[m] for m in range(monate))
        o["BW Rente Nachlass", g] = sum(w ** m * (1 - s[m]) * rente[m] for m in range(12 * a["g"]))
        # Zahlungen nach dem Planende: der Teil, den der Auszahlplan nicht abdeckt
        o["BW Rente nach Planende", g] = sum(w ** m * s[m] * rente[m] for m in range(12 * n, monate))
    return o


if __name__ == "__main__":
    print("Steigung der Fortschreibung:", B)
    for titel, abw in (("Grundfall", {}), ("Trend 0,8 %", dict(s=0.008)), ("DAV 2. Ordnung", dict(basis="DAV 2. Ordnung")),
                       ("Einbruch zu Beginn", dict(pfad="Einbruch zu Beginn")), ("Einbruch spät", dict(pfad="Einbruch spät")), ("Rendite -2 %", dict(iP=-0.02)),
                       ("Marktvergleich 66/10", dict(x=66, g=10))):
        print("\n" + titel)
        for k, v in rechne(**abw).items():
            if k not in ("Depot", "Raten"):
                print("  ", " ".join(k) if isinstance(k, tuple) else k, "=", round(v, 4) if isinstance(v, float) else v)
