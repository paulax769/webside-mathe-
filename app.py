from flask import Flask, render_template_string, request, jsonify
import math
import os

app = Flask(__name__)

# ==============================
# MATHEMATISCHE PRÜFFUNKTIONEN
# ==============================

def ist_primzahl(n):
    if n < 2:
        return False
    if n in (2, 3):
        return True
    if n % 2 == 0 or n % 3 == 0:
        return False
    i = 5
    grenze = math.isqrt(n)
    while i <= grenze:
        if n % i == 0 or n % (i + 2) == 0:
            return False
        i += 6
    return True

def ist_quadratzahl(n):
    if n < 1:
        return False
    w = math.isqrt(n)
    return w * w == n

def ist_dreieckszahl(n):
    if n < 1:
        return False
    test = 8 * n + 1
    w = math.isqrt(test)
    return w * w == test

def ist_fibonacci(n):
    if n < 1:
        return False
    t1 = 5 * n * n + 4
    t2 = 5 * n * n - 4
    return (math.isqrt(t1) ** 2 == t1) or (math.isqrt(t2) ** 2 == t2)

def ist_vollkommen(n):
    if n < 2:
        return False
    teiler_summe = 1
    for i in range(2, int(math.isqrt(n)) + 1):
        if n % i == 0:
            teiler_summe += i
            if i != n // i:
                teiler_summe += n // i
    return teiler_summe == n

def ist_palindrom(n):
    s = str(n)
    return len(s) > 1 and s == s[::-1]

def collatz_folge(n, max_schritte=10000):
    if n < 1:
        return [], 0, n, False
    folge = [n]
    aktuell = n
    schritte = 0
    hoechster = n
    while aktuell != 1 and schritte < max_schritte:
        if aktuell % 2 == 0:
            aktuell = aktuell // 2
        else:
            aktuell = 3 * aktuell + 1
        folge.append(aktuell)
        schritte += 1
        if aktuell > hoechster:
            hoechster = aktuell
    erreicht_eins = (aktuell == 1)
    return folge, schritte, hoechster, erreicht_eins

def ist_collatz_zahl(n):
    if n < 1:
        return False
    _, _, _, erreicht_eins = collatz_folge(n)
    return erreicht_eins

# ==============================
# ZAHLENARTEN & ERKLÄRUNGEN
# ==============================

ZAHLENARTEN = {
    "primzahlen": {
        "name": "Primzahlen",
        "bedeutung": "Eine natürliche Zahl größer als 1, die nur durch 1 und sich selbst ohne Rest teilbar ist.",
        "besonderheit": "Jede größere natürliche Zahl lässt sich eindeutig als Produkt aus Primzahlen schreiben. Sie bilden das Fundament moderner Verschlüsselung (z. B. im Internet) und werden nach oben hin immer seltener, hören aber nie auf.",
        "check": ist_primzahl
    },
    "quadratzahlen": {
        "name": "Quadratzahlen",
        "bedeutung": "Eine Zahl, die entsteht, wenn man eine natürliche Zahl mit sich selbst multipliziert (n · n = n²).",
        "besonderheit": "Sie lassen sich als perfektes Quadrat aus Punkten oder Steinen legen und haben immer eine ungerade Anzahl an Teilern. Der Abstand zwischen benachbarten Quadratzahlen wächst stets um 2 (1, 4, 9, 16, 25 ... Abstände: +3, +5, +7, +9).",
        "check": ist_quadratzahl
    },
    "fibonacci": {
        "name": "Fibonacci-Zahlen",
        "bedeutung": "Zahlenfolge, die mit 1 und 1 beginnt; jede nächste Zahl ist die Summe der beiden vorherigen Zahlen.",
        "besonderheit": "Sie taucht in Wachstumsprozessen und vielen Naturformen auf (z. B. Samenstände, Tannenzapfen, Spiralen). Das Verhältnis aufeinanderfolgender Fibonacci-Zahlen nähert sich dem Goldenen Schnitt (ca. 1,618) an.",
        "check": ist_fibonacci
    },
    "dreieckszahlen": {
        "name": "Dreieckszahlen",
        "bedeutung": "Die Summe aller natürlichen Zahlen von 1 bis zu einer Zahl n (1 + 2 + 3 + ... + n).",
        "besonderheit": "Mit ihnen lässt sich ein gleichseitiges Dreieck legen – genau wie Kugeln beim Billard (15) oder Kegel beim Bowling (10). Zwei aufeinanderfolgende Dreieckszahlen ergeben zusammen immer eine Quadratzahl.",
        "check": ist_dreieckszahl
    },
    "vollkommen": {
        "name": "Vollkommene Zahlen",
        "bedeutung": "Eine Zahl, die genau so groß ist wie die Summe aller ihrer echten Teiler (ohne die Zahl selbst).",
        "besonderheit": "Sie sind extrem selten: Die ersten sind 6 (1+2+3=6), 28 (1+2+4+7+14=28), 496 und 8128. Bis heute ist ungelöst, ob es unendlich viele vollkommene Zahlen gibt.",
        "check": ist_vollkommen
    },
    "palindrome": {
        "name": "Zahlenpalindrome",
        "bedeutung": "Eine mehrstellige Zahl, die vorwärts und rückwärts gelesen exakt dieselbe Ziffernfolge hat.",
        "besonderheit": "Sie besitzen eine reine Ziffern-Symmetrie. Jedes zweistellige Zahlenpalindrom (11, 22, 33 ... 99) ist automatisch durch 11 teilbar.",
        "check": ist_palindrom
    },
    "collatz": {
        "name": "Collatz-Zahlen",
        "bedeutung": "Startzahlen für die Collatz-Folge (3n+1-Problem): Ist eine Zahl gerade, teilt man sie durch 2; ist sie ungerade, rechnet man 3n + 1.",
        "besonderheit": "Nach der berühmten Collatz-Vermutung landet jede positive ganze Zahl irgendwann bei 1 (über 4 → 2 → 1). Selbst kleine Startzahlen können zwischendurch stark ansteigen und viele Schritte benötigen – ein endgültiger mathematischer Beweis für alle Zahlen fehlt bis heute.",
        "check": ist_collatz_zahl
    }
}

def einzel_erklaerung(key, n):
    if key == "primzahlen":
        return f"{n} ist größer als 1 und hat nur die Teiler 1 und {n}."
    if key == "quadratzahlen":
        w = math.isqrt(n)
        return f"{w} · {w} = {n}."
    if key == "fibonacci":
        return f"{n} ist ein Glied der Fibonacci-Folge (Summe der beiden Vorgänger)."
    if key == "dreieckszahlen":
        k = int((-1 + math.isqrt(1 + 8 * n)) // 2)
        return f"Summe der Zahlen von 1 bis {k} ergibt {n}."
    if key == "vollkommen":
        teiler = [i for i in range(1, n) if n % i == 0]
        return f"Echte Teiler: {' + '.join(map(str, teiler))} = {n}."
    if key == "palindrome":
        return f"Vorwärts und rückwärts gelesen bleibt {n} gleich."
    if key == "collatz":
        folge, schritte, hoechster, _ = collatz_folge(n)
        vorschau = " → ".join(map(str, folge[:10]))
        if len(folge) > 10:
            vorschau += " → … → 1"
        return f"{schritte} Schritte bis 1 (Höchstwert: {hoechster}) | Folge: {vorschau}"
    return ""

# ==============================
# HTML + CSS + JAVASCRIPT
# ==============================

HTML_PAGE = """
<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Zahlen-Werkstatt</title>
<style>
  :root {
    --bg: #f5f4f0;
    --card: #ffffff;
    --subtle: #eceae4;
    --text: #1b1c1e;
    --muted: #595d62;
    --line: #dad6ce;
    --primary: #1d4ed8;
    --primary-soft: #eef2ff;
    --ok-bg: #eaf6ee;
    --ok-line: #b7e1c4;
    --ok-text: #165b33;
  }

  * {
    box-sizing: border-box;
  }

  body {
    margin: 0;
    background: var(--bg);
    color: var(--text);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    line-height: 1.55;
  }

  header {
    background: var(--card);
    border-bottom: 1px solid var(--line);
    padding: 20px 6%;
  }

  header h1 {
    margin: 0;
    font-size: 22px;
    font-weight: 700;
  }

  header p {
    margin: 4px 0 0 0;
    color: var(--muted);
    font-size: 14px;
  }

  main {
    max-width: 980px;
    margin: 32px auto;
    padding: 0 20px 60px;
    display: grid;
    gap: 28px;
  }

  .panel {
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: 10px;
    padding: 26px;
  }

  .panel h2 {
    margin: 0 0 6px 0;
    font-size: 19px;
  }

  .panel .desc {
    margin: 0 0 18px 0;
    color: var(--muted);
    font-size: 14.5px;
  }

  .form-row {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    align-items: center;
  }

  label {
    font-size: 13px;
    font-weight: 600;
    color: var(--muted);
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  input, select {
    padding: 10px 12px;
    font-size: 15px;
    border: 1px solid var(--line);
    border-radius: 7px;
    background: #fff;
    color: var(--text);
  }

  input[type="number"] {
    width: 165px;
    font-family: "SFMono-Regular", Consolas, monospace;
  }

  button {
    padding: 11px 18px;
    font-size: 14.5px;
    font-weight: 600;
    border: none;
    border-radius: 7px;
    background: var(--primary);
    color: #fff;
    cursor: pointer;
    align-self: flex-end;
  }

  button:hover {
    opacity: 0.92;
  }

  .output {
    margin-top: 20px;
  }

  .art-card {
    border: 1px solid var(--ok-line);
    background: var(--ok-bg);
    border-radius: 8px;
    padding: 16px 18px;
    margin-bottom: 12px;
  }

  .art-card.none {
    border-color: var(--line);
    background: var(--subtle);
  }

  .art-title {
    font-size: 16px;
    font-weight: 700;
    color: var(--ok-text);
    margin: 0 0 6px 0;
  }

  .art-card.none .art-title {
    color: var(--text);
  }

  .art-card p {
    margin: 4px 0;
    font-size: 14px;
  }

  .treffer-liste {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-top: 14px;
    max-height: 360px;
    overflow-y: auto;
    padding: 4px;
  }

  .zahl-badge {
    background: var(--primary-soft);
    color: var(--primary);
    border: 1px solid #c7d2fe;
    font-family: "SFMono-Regular", Consolas, monospace;
    font-weight: 700;
    font-size: 13.5px;
    padding: 4px 9px;
    border-radius: 6px;
  }

  .info-box {
    background: var(--subtle);
    border-left: 3px solid var(--primary);
    padding: 12px 14px;
    border-radius: 4px;
    margin-bottom: 14px;
    font-size: 14px;
  }

  .fehler {
    color: #b91c1c;
    font-weight: 600;
    font-size: 14px;
    margin-top: 10px;
  }
</style>
</head>
<body>

<header>
  <h1>Zahlen-Werkstatt</h1>
  <p>Zahlenarten bestimmen und passende Zahlen in einem Intervall (bis 1.000.000) suchen</p>
</header>

<main>
  <section class="panel">
    <h2>1. Zahl eingeben &amp; Zahlenart bestimmen</h2>
    <p class="desc">Gib eine natürliche Zahl ein. Das Programm prüft, zu welchen Zahlenarten sie gehört, und erklärt deren Bedeutung und Besonderheit.</p>

    <div class="form-row">
      <label>
        Zahl eingeben
        <input type="number" id="einzel-zahl" min="1" max="1000000000" value="27" onkeydown="if(event.key==='Enter') analysiereZahl()">
      </label>
      <button onclick="analysiereZahl()">Zahl prüfen</button>
    </div>

    <div id="einzel-ergebnis" class="output"></div>
  </section>

  <section class="panel">
    <h2>2. Alle Zahlen einer Zahlenart im Intervall finden</h2>
    <p class="desc">Wähle eine Zahlenart und ein Intervall (bis maximal 1.000.000). Es werden alle passenden Zahlen im Bereich ausgegeben.</p>

    <div class="form-row">
      <label>
        Zahlenart
        <select id="intervall-art">
          {% for key, info in zahlenarten.items() %}
            <option value="{{ key }}">{{ info.name }}</option>
          {% endfor %}
        </select>
      </label>
      <label>
        Von (Start)
        <input type="number" id="intervall-von" min="1" max="1000000" value="1">
      </label>
      <label>
        Bis (Ende)
        <input type="number" id="intervall-bis" min="1" max="1000000" value="100">
      </label>
      <button onclick="sucheImIntervall()">Zahlen suchen</button>
    </div>

    <div id="intervall-ergebnis" class="output"></div>
  </section>
</main>

<script>
  const ZAHLENARTEN_INFO = {{ info_json | safe }};

  async function analysiereZahl() {
    const input = document.getElementById("einzel-zahl");
    const out = document.getElementById("einzel-ergebnis");
    const n = parseInt(input.value, 10);

    if (isNaN(n) || n < 1) {
      out.innerHTML = '<div class="fehler">Bitte gib eine natürliche Zahl ab 1 ein.</div>';
      return;
    }

    const res = await fetch("/api/zahl?n=" + n);
    const data = await res.json();

    if (data.treffer.length === 0) {
      out.innerHTML = `
        <div class="art-card none">
          <div class="art-title">Für die Zahl ${n} trifft hier keine der hinterlegten Zahlenarten zu.</div>
          <p>Probiere gerne weitere Zahlen wie <strong>2</strong>, <strong>6</strong>, <strong>16</strong>, <strong>27</strong> oder <strong>121</strong> aus.</p>
        </div>
      `;
      return;
    }

    let html = `<p style="margin: 0 0 12px 0; font-size: 14.5px;">Die Zahl <strong>${n}</strong> gehört zu <strong>${data.treffer.length}</strong> Zahlenart(en):</p>`;

    for (const item of data.treffer) {
      const meta = ZAHLENARTEN_INFO[item.key];
      html += `
        <article class="art-card">
          <div class="art-title">${meta.name} – ${item.hinweis}</div>
          <p><strong>Was bedeutet diese Zahlenart?</strong> ${meta.bedeutung}</p>
          <p><strong>Was ist daran besonders?</strong> ${meta.besonderheit}</p>
        </article>
      `;
    }

    out.innerHTML = html;
  }

  async function sucheImIntervall() {
    const art = document.getElementById("intervall-art").value;
    let von = parseInt(document.getElementById("intervall-von").value, 10);
    let bis = parseInt(document.getElementById("intervall-bis").value, 10);
    const out = document.getElementById("intervall-ergebnis");

    if (isNaN(von) || isNaN(bis) || von < 1 || bis < 1) {
      out.innerHTML = '<div class="fehler">Bitte gib gültige positive Zahlen für Start und Ende ein.</div>';
      return;
    }

    if (von > 1000000 || bis > 1000000) {
      out.innerHTML = '<div class="fehler">Das maximale Intervall geht bis 1.000.000.</div>';
      return;
    }

    if (von > bis) {
      const temp = von;
      von = bis;
      bis = temp;
    }

    out.innerHTML = '<p style="color: var(--muted);">Berechne Zahlen...</p>';

    const res = await fetch(`/api/intervall?art=${encodeURIComponent(art)}&von=${von}&bis=${bis}`);
    const data = await res.json();
    const meta = ZAHLENARTEN_INFO[art];

    let html = `
      <div class="info-box">
        <strong>${meta.name}</strong> im Intervall von <strong>${von}</strong> bis <strong>${bis}</strong><br>
        <strong>Bedeutung:</strong> ${meta.bedeutung}<br>
        <strong>Besonderheit:</strong> ${meta.besonderheit}
      </div>
    `;

    if (data.zahlen.length === 0) {
      html += `<p>Im Intervall von <strong>${von}</strong> bis <strong>${bis}</strong> liegen keine <strong>${meta.name}</strong>.</p>`;
    } else {
      html += `<p>Gefunden: <strong>${data.zahlen.length}</strong> Zahl(en)</p><div class="treffer-liste">`;
      for (const item of data.zahlen) {
        if (typeof item === "object" && item !== null) {
          html += `<span class="zahl-badge" title="${item.schritte} Schritte bis 1">${item.zahl} <small style="font-weight:500;">(${item.schritte} Sch.)</small></span>`;
        } else {
          html += `<span class="zahl-badge">${item}</span>`;
        }
      }
      html += `</div>`;
    }

    out.innerHTML = html;
  }

  analysiereZahl();
  sucheImIntervall();
</script>

</body>
</html>
"""

# ==============================
# ROUTEN
# ==============================

@app.route("/")
def start():
    info_fuer_js = {
        key: {
            "name": val["name"],
            "bedeutung": val["bedeutung"],
            "besonderheit": val["besonderheit"]
        }
        for key, val in ZAHLENARTEN.items()
    }
    return render_template_string(
        HTML_PAGE,
        zahlenarten=ZAHLENARTEN,
        info_json=info_fuer_js
    )

@app.route("/api/zahl")
def api_zahl():
    n = int(request.args.get("n", 0))
    treffer = []
    if n >= 1:
        for key, val in ZAHLENARTEN.items():
            if val["check"](n):
                treffer.append({
                    "key": key,
                    "name": val["name"],
                    "hinweis": einzel_erklaerung(key, n)
                })
    return jsonify({"zahl": n, "treffer": treffer})

@app.route("/api/intervall")
def api_intervall():
    art = request.args.get("art", "primzahlen")
    von = int(request.args.get("von", 1))
    bis = int(request.args.get("bis", 100))

    if art not in ZAHLENARTEN:
        art = "primzahlen"
    if von > bis:
        von, bis = bis, von

    von = max(1, von)
    bis = min(1000000, bis)

    if art == "collatz":
        gefunden = []
        for z in range(von, bis + 1):
            _, schritte, _, erreicht = collatz_folge(z)
            if erreicht:
                gefunden.append({"zahl": z, "schritte": schritte})
    else:
        check_fn = ZAHLENARTEN[art]["check"]
        gefunden = [z for z in range(von, bis + 1) if check_fn(z)]

    return jsonify({
        "art": art,
        "von": von,
        "bis": bis,
        "zahlen": gefunden
    })

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"Zahlen-Werkstatt läuft unter: http://0.0.0.0:{port}")
    app.run(host="0.0.0.0", port=port, debug=False)