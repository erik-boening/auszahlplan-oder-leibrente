"""Wandelt die SVG-Formeln aus formeln.json in DAX-Measures um.

Die Zeichenumrisse stehen danach fest im Measure. Die mit \\cssId markierten Zahlen setzt
DAX beim Öffnen aus einzelnen TeX-Ziffern zusammen.  Aufruf:  python formeln_zu_dax.py
"""
import json
import os
import re
import xml.etree.ElementTree as ET

HIER = os.path.dirname(os.path.abspath(__file__))
SVG = json.load(open(os.path.join(HIER, "formeln.json"), encoding="utf-8"))
NS, XL = "{http://www.w3.org/2000/svg}", "{http://www.w3.org/1999/xlink}href"
BREITE, HOEHE = 25000, 3060          # gemeinsame Zeichenfläche, damit alle Formeln gleich groß sind


def wurzel(name):
    return ET.fromstring(re.search(r"<svg[\s\S]*</svg>", SVG[name]).group(0))


def umrisse(w):
    return {p.get("id"): p.get("d") for p in w.iter(NS + "path") if p.get("id")}


ZIFFERN = {}
for _id, _d in umrisse(wurzel("ziffern")).items():
    _c = chr(int(_id.rsplit("-", 1)[1], 16))
    ZIFFERN[{".": "p", ",": "c"}.get(_c, "z" + _c)] = _d


def zerlege(name):
    w = wurzel(name)
    d, ids, teile, zahlen = umrisse(w), {}, [], {}

    def lauf(e, tx, ty, s):
        for c in e:
            art = c.tag.replace(NS, "")
            if art in ("defs", "text", "title"):
                continue
            x, y, q = tx, ty, s
            for f, arg in re.findall(r"(translate|scale)\(([^)]+)\)", c.get("transform") or ""):
                v = [float(z) for z in re.split("[ ,]+", arg)]
                if f == "translate":
                    x, y = x + q * v[0], y + q * (v[1] if len(v) > 1 else 0)
                elif len(v) == 1:
                    q *= v[0]
            if art == "g":
                if re.fullmatch(r"n\d", c.get("id") or ""):
                    for g in c:
                        if g.get("data-idbox"):
                            y += q * float(re.search(r"translate\(0,\s*([-\d.]+)\)", g.get("transform")).group(1))
                    zahlen[int(c.get("id")[1])] = (round(x), round(y))
                else:
                    lauf(c, x, y, q)
            elif art == "rect":
                teile.append("<rect x='%d' y='%d' width='%d' height='%d'/>" % tuple(
                    round(z) for z in (x + q * float(c.get("x") or 0), y + q * float(c.get("y") or 0),
                                       q * float(c.get("width")), q * float(c.get("height")))))
            else:
                i = ids.setdefault(c.get(XL)[1:], "g%d" % len(ids))
                if abs(q - 1) < 1e-9:
                    teile.append("<use href='%%23%s' x='%d' y='%d'/>" % (i, round(x), round(y)))
                else:
                    teile.append("<use href='%%23%s' transform='translate(%d,%d) scale(%.3g)'/>" % (i, round(x), round(y), q))
    lauf(w, 0, 0, 1)
    glyphen = "".join("<path id='%s' d='%s'/>" % (i, d[h]) for h, i in ids.items())
    glyphen += "".join("<path id='%s' d='%s'/>" % z for z in ZIFFERN.items())
    return glyphen, "".join(teile), zahlen, [float(z) for z in w.get("viewBox").split()]


def measure(name, ausdruecke, farbe, vorab=""):
    glyphen, formel, zahlen, vb = zerlege(name)
    assert len(zahlen) == len(ausdruecke), name
    dx, dy = round((BREITE - vb[2]) / 2), round(HOEHE / 2 - (vb[1] + vb[3] / 2))

    def wahl(f):
        return "SWITCH ( _i, " + ", ".join("%d, %s" % (i, f(i)) for i in sorted(zahlen)) + " )"
    return vorab + "\n".join("VAR _n%d = %s" % (i + 1, a) for i, a in enumerate(ausdruecke)) + f"""
VAR _ziffern =
    CONCATENATEX (
        GENERATESERIES ( 1, {len(zahlen)}, 1 ),
        VAR _i = [Value]
        VAR _s = {wahl(lambda i: f'_n{i}')}
        VAR _x = {wahl(lambda i: zahlen[i][0])}
        VAR _y = {wahl(lambda i: zahlen[i][1])}
        RETURN
            CONCATENATEX (
                GENERATESERIES ( 1, LEN ( _s ), 1 ),
                VAR _k = [Value]
                VAR _c = MID ( _s, _k, 1 )
                VAR _l = LEFT ( _s, _k - 1 )
                VAR _punkte = LEN ( _l ) - LEN ( SUBSTITUTE ( SUBSTITUTE ( _l, ".", "" ), ",", "" ) )
                RETURN
                    "<use href='%23" & SWITCH ( _c, ".", "p", ",", "c", "z" & _c ) & "' x='" & _x + 500 * ( _k - 1 ) - 222 * _punkte & "' y='" & _y & "'/>",
                "",
                [Value], ASC
            ),
        "",
        [Value], ASC
    )
VAR _glyphen = "{glyphen}"
VAR _formel = "{formel}"
RETURN
    "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {BREITE} {HOEHE}'><defs>" & _glyphen & "</defs><g fill='{farbe}' transform='translate({dx},{dy}) scale(1,-1)'>" & _formel & _ziffern & "</g></svg>\""""


_ZAEHLER = [0]


def fmt(ausdruck, muster="#,0"):
    """Zahl als deutscher Text, ohne FORMAT: Power BI wendet dessen Gebietsschema nicht immer an.
    Verkettet werden nur ganze Zahlen, die Trennzeichen setzt der Ausdruck selbst."""
    _ZAEHLER[0] += 1
    i = _ZAEHLER[0]
    n = len(muster.split(".")[1]) if "." in muster else 0
    v, w, g = f"_v{i}", f"_w{i}", f"_g{i}"
    block = lambda x: f'RIGHT ( "00" & {x}, 3 )'
    if muster.startswith("#,"):
        ganz = (f'IF ( {g} >= 1000000, INT ( {g} / 1000000 ) & "." & {block(f"MOD ( INT ( {g} / 1000 ), 1000 )")} & "." & {block(f"MOD ( {g}, 1000 )")}, '
                f'IF ( {g} >= 1000, INT ( {g} / 1000 ) & "." & {block(f"MOD ( {g}, 1000 )")}, {g} & "" ) )')
    else:
        ganz = f'{g} & ""'
    nachkomma = f' & "," & RIGHT ( "{"0" * n}" & CONVERT ( ROUND ( ( {w} - {g} ) * {10 ** n}, 0 ), INTEGER ), {n} )' if n else ""
    return (f"(\n    VAR {v} = {ausdruck}\n    VAR {w} = ROUND ( ABS ( {v} ), {n} )\n    VAR {g} = CONVERT ( TRUNC ( {w} ), INTEGER )\n"
            f'    RETURN IF ( ISBLANK ( {v} ), "", {ganz}{nachkomma} )\n)')


def pfad(ausdruck, name):
    return f"CALCULATE ( {ausdruck}, 'P Renditepfad'[Renditepfad] = \"{name}\" )"


VORAB = "VAR _z = [z Planende]\nVAR _drei = [x Startalter] + 3\n"
RATE = "CALCULATE ( [Monatsrate], 'Alter'[Alter] = _drei )"
SUMME = "CALCULATE ( [Summe Plan], 'Alter'[Alter] = _z )"
FORMELN = {
    "Formel 1": measure("f1", [fmt("100 * [Lebt noch Frauen]", "0.0")], "%2312263A"),
    "Formel 2": measure("f2", [fmt("[K Kapital]"), fmt("[ä Unisex]", "0.00"), fmt("1 + [Rentenkosten]", "0.000"), fmt("[Garantierente]")], "white"),
    "Formel 3": measure("f3", [fmt("[Break-even-Alter]"), fmt("[Break-even nur Garantie]")], "white"),
    "Formel 4": measure("f4", [fmt("CALCULATE ( [BW Plan zu Lebzeiten], 'Geschlecht'[Geschlecht] = \"Frau\" )"), fmt("CALCULATE ( [BW Plan Nachlass], 'Geschlecht'[Geschlecht] = \"Frau\" )")], "white"),
    "Formel 5": measure("f5", [fmt("_drei"), fmt(pfad(RATE, "Einbruch zu Beginn")), fmt(pfad(RATE, "Konstant")),
                               fmt(pfad(SUMME, "Einbruch zu Beginn")), fmt(pfad(SUMME, "Konstant"))], "white", VORAB),
}

if __name__ == "__main__":
    for n, t in FORMELN.items():
        open(os.path.join(HIER, n + ".dax"), "w", encoding="utf-8").write(t)
        print(n, len(t), "Zeichen")
