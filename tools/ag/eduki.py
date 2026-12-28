"""eduki-Fassung der Schach-AG: gleiche Aufgaben, Spiele und Lösungen, aber der Ablauf läuft ganz am Brett.

  ../ChessLeo/venv/bin/python -I tools/build_ag.py --eduki      schreibt nach _build/ag/eduki (nie nach downloads/)

Warum eine eigene Fassung (Antwort des eduki-Teams vom 28.12.2026 und Hilfe-Center):
- Das Material muss nach dem Herunterladen sofort und ohne andere Anwendungen einsetzbar sein. Auf der Website beginnt
  „Neues“ mit der App am Beamer, hier steht dort der Weg am Brett. Die App ist ein freiwilliger Zusatz (Seite 28).
- Erlaubt ist ein Verweis auf die eigene Website, nicht auf andere Plattformen. QR-Code und Adresse
  bleiben deshalb wie auf der Website (Nutzer, 28.12.2026).
- KI-Nutzung muss im Material stehen (Quellenangaben), zusätzlich zur Angabe beim Hochladen.
- Kostenlose Downloads gelten dort nur für den eigenen Unterricht. Darum steht hier kein „Weitergeben erlaubt“.

Die Änderungen sind Ersetzungen mit fester Trefferzahl: Ändert sich der Kurs, bricht der Build ab, statt still einen
alten Satz stehen zu lassen.
"""
import re

LICENCE = "Kostenlos auf eduki · Mit KI-Unterstützung erstellt"
APP_PAGE = 28

# „Neues“ am Brett, je Treffen: (Was Sie tun, Was Sie sagen können). Stellungen: check_boards().
NEUES = {
    1: ("Am Vorführbrett: Brett so drehen, dass rechts unten ein helles Feld liegt. Linien (Buchstaben) und Reihen "
        "(Zahlen) zeigen. Turm in die Mitte: gerade, so weit er will. Eine eigene Figur in den Weg stellen (davor ist "
        "Schluss), dann eine gegnerische (die darf er schlagen). Dann den Läufer auf ein helles Feld stellen: Zwei "
        "Kinder fahren mit dem Finger je eine Schräge entlang. Fragen: Welche Farbe haben alle Felder? Merksatz an die "
        "Tafel.", None),
    2: ("Die Dame in die Mitte stellen. Ein Kind zeigt die geraden Wege (wie der Turm), ein zweites die schrägen (wie der "
        "Läufer). Dann die Werte als Treppe aufstellen: Bauer, Springer und Läufer, Turm, Dame. Werte an die Tafel. Zum "
        "Schluss Dame weiß d1, Turm schwarz d5, Läufer schwarz b7: Soll die Dame den Turm schlagen? Nein, der Läufer "
        "schlägt zurück.", None),
    3: ("König in die Mitte: ein Feld in jede Richtung, nie auf ein angegriffenes Feld. Dann die drei Notausgänge: König "
        "weiß e1, Turm weiß a4, Läufer weiß b5, Turm schwarz e8. Weglaufen (zum Beispiel nach d1), blockieren (Turm nach "
        "e4), Angreifer schlagen (Läufer schlägt e8). Danach Bild A (Matt) und Bild B (Patt) aus Rätselblatt 3 aufbauen. "
        "Den König schlägt man nie. Kann er nicht mehr entkommen, ist das Spiel vorbei.", None),
    4: ("Einen Springer in die Mitte stellen und die acht Felder mit Steinen markieren lassen. Figuren dazwischenstellen: "
        "Er springt darüber und schlägt nur dort, wo er landet. Dann an den Rand (Feld a4): nur vier Felder. In der Ecke: "
        "nur zwei.", None),
    5: ("Bauer weiß auf e2: ein Feld geradeaus, beim ersten Zug auch zwei. Eine Figur auf e3 hält ihn auf. Schwarze "
        "Figuren auf d3 und f3 darf er schlagen, denn er schlägt schräg. Auf der letzten Reihe wird er zur Dame. Dann die "
        "Grundstellung vormachen: Türme in die Ecken, daneben die Springer, dann die Läufer. Die Dame auf ihre Farbe, der "
        "König daneben. Davor acht Bauern.", None),
    6: ("Rochade vormachen: König e1, Türme a1 und h1. Der König zieht zwei Felder zum Turm, der Turm springt über ihn auf "
        "das Feld daneben. Drei Kinder machen es nach, kurz und lang. Dann die drei Gesetze: Beide haben noch nie gezogen. "
        "Dazwischen steht nichts. Der König steht nicht im Schach, zieht nicht über ein angegriffenes Feld und landet auf "
        "keinem.", None),
}
ABSCHLUSS = {
    1: "„Zu Hause: Rätselblatt 1. Dafür gibt es einen Haken im Schach-Pass.“",
    2: "„Zu Hause: Rätselblatt 2. Fragt vor jedem Schlagen: Wer schlägt zurück?“",
    3: "„Zu Hause: Rätselblatt 3. Baut die Bilder ruhig am Brett nach.“",
    4: "„Zu Hause: Rätselblatt 4. Und zeigt jemandem, wie der Springer springt.“",
    5: "„Zu Hause: Rätselblatt 5. Spielt Bauern-Krieg mit euren Eltern!“",
}
TIGHT = {
    1: "Linien und Reihen weglassen. Bild B gemeinsam am Vorführbrett.",
    2: "Das Beispiel mit Dame, Turm und Läufer weglassen. Die Rätsel-Runde wird Hausaufgabe.",
}

SOURCES = [
    ("Texte, Rätsel, Spiele", "Selbst erstellt mit Unterstützung von Claude (Anthropic). Der Kurs, seine Aufgaben und "
                              "Spielregeln sind eigene. Die Inhalte wurden geprüft."),
    ("Stellungen und Lösungen", "Mit Schachprogrammen nachgerechnet (python-chess, Stockfish)."),
    ("Brettbilder und Zeichen", "Selbst erstellt mit einem eigenen Programm, geschrieben mit Unterstützung von Claude "
                                "(Anthropic)."),
    ("Schachfiguren", "Eigener Figurensatz „Klassisch“, erstellt mit der Bild-KI von Google, ausgewählt und nachbearbeitet."),
    ("Coach Vogel", "Eigene Figur von ChessLeo Academy, erstellt mit der Bild-KI von Google, ausgewählt und nachbearbeitet."),
    ("Schrift", "Outfit, © The Outfit Project Authors, SIL Open Font License 1.1, github.com/Outfitio/Outfit-Fonts"),
]


def check_boards(chess):
    """Die Beispielstellungen aus NEUES stimmen (schwarzer/weißer König steht nur zum Prüfen abseits)."""
    bad = []

    def board(fen):
        return chess.Board(fen + " w - - 0 1")

    b = board("7k/1b6/8/3r4/8/8/8/K2Q4")  # Treffen 2: Dxd5, Lxd5
    m = chess.Move.from_uci("d1d5")
    if m not in b.legal_moves:
        bad.append("T2: Dame schlägt d5 nicht")
    else:
        b.push(m)
        if chess.Move.from_uci("b7d5") not in b.legal_moves:
            bad.append("T2: Läufer schlägt nicht zurück")
    b = board("4r3/7k/8/1B6/R7/8/8/4K3")  # Treffen 3: weglaufen, blockieren, schlagen
    if not b.is_check() or any(chess.Move.from_uci(u) not in b.legal_moves for u in ("e1d1", "a4e4", "b5e8")):
        bad.append("T3: Notausgänge stimmen nicht")
    knight = {sq: len(chess.SquareSet(chess.BB_KNIGHT_ATTACKS[sq])) for sq in (chess.E4, chess.A4, chess.A1)}
    if list(knight.values()) != [8, 4, 2]:
        bad.append(f"T4: Springerfelder {knight}")
    pawn = {m.uci() for m in board("7k/8/8/8/8/3n1n2/4P3/K7").legal_moves if m.from_square == chess.E2}
    if pawn != {"e2e3", "e2e4", "e2d3", "e2f3"}:
        bad.append(f"T5: Bauer e2 {pawn}")
    if any(m.from_square == chess.E2 for m in board("7k/8/8/8/8/4n3/4P3/K7").legal_moves):
        bad.append("T5: Figur auf e3 hält den Bauern nicht auf")
    castle = chess.Board("4k3/8/8/8/8/8/8/R3K2R w KQ - 0 1")
    if not {"e1g1", "e1c1"} <= {m.uci() for m in castle.legal_moves}:
        bad.append("T6: Rochade")
    return bad


def adapt(C):
    """Texte aus content.py für diesen Lauf umstellen (nur im Speicher)."""
    C.ROUTINE = [(m, n, "Sie zeigen das Neue am Vorführbrett, die Kinder machen mit. Merksatz an die Tafel." if n == "Neues"
                  else t) for m, n, t in C.ROUTINE]
    for m in C.MEETINGS:
        n, steps, hits = m["n"], [], 0
        for t, phase, do, say in m["steps"]:
            if phase == "Neues":
                do, say, hits = NEUES[n][0], NEUES[n][1] or say, hits + 1
            elif phase == "Abschluss" and n in ABSCHLUSS:
                say = ABSCHLUSS[n]
            steps.append((t, phase, do, say))
        assert hits == 1, f"Treffen {n}: Schritt „Neues“ fehlt"
        m["steps"] = steps
        m["tight"] = TIGHT.get(n, m["tight"])
    drop = "Das Gerät oder der Beamer streikt."
    fixes = [(" In der App spricht Coach Vogel die Erklärungen.", ""),
             ("Zu Hause holt es die Lektion in der App oder das Rätselblatt nach.", "Zu Hause holt es das Rätselblatt nach.")]
    assert any(q == drop for q, _ in C.SITUATIONS)
    text = "\n".join(a for _, a in C.SITUATIONS)
    assert all(text.count(old) == 1 for old, _ in fixes), "Häufige Situationen geändert"
    out = []
    for q, a in C.SITUATIONS:
        for old, new in fixes:
            a = a.replace(old, new)
        if q != drop:
            out.append((q, a))
    C.SITUATIONS = out


def swap(text, pairs, where):
    for old, new, count in pairs:
        found = text.count(old)
        if found != count:
            raise SystemExit(f"eduki, {where}: „{old[:70]}“ {found}-mal gefunden, erwartet {count}")
        text = text.replace(old, new)
    return text


def edit(page, pairs, where):
    body, label, full = page
    return swap(body, pairs, where), label, full


def app_page(pages, page, esc, C):
    """Die App-Seite der Website, gekürzt und als Zusatz gekennzeichnet."""
    rows = "".join(f"<tr><td><b>{m['n']}</b></td><td>{esc(m['app'])}</td><td>{esc(m['app_plan'])}</td></tr>"
                   for m in C.MEETINGS)
    return page(
        f'<div class="head"><h2>Wer möchte: eine App dazu</h2></div>'
        f'<p><b>Dieser Kurs braucht keine App.</b> Wenn Ihre Schule ChessLeo Academy hat, kann Coach Vogel den Anfang von '
        f'„Neues“ am Beamer erklären (höchstens 7 Minuten), danach geht es am Brett weiter. Die App kommt vom Autor '
        f'dieses Kurses und ist kostenpflichtig. Es gibt sie nur für iPhone, iPad und Mac.</p>'
        f'<div class="cols"><div><h3>So geht es</h3><ul>'
        f'<li>Ein iPad oder Mac für die ganze Gruppe, am Beamer oder großen Bildschirm, mit Ton.</li>'
        f'<li>Die Lektionen stehen in der <b>Schach-Grundschule</b>, 1. Klasse. Alle acht sind von Anfang an offen.</li>'
        f'<li><b>„Weiter“</b> geht zum nächsten Schritt, bei Minispielen erst, wenn die Aufgabe gelöst ist.</li>'
        f'<li>Der Prolog der App kann den Einstieg auf Seite 5 ersetzen. Prolog und Aufwärm-Quiz lassen sich '
        f'„Überspringen“.</li></ul></div>'
        f'<div><h3>Gut zu wissen</h3><ul>'
        f'<li>Zu Hause zählen App und Rätselblatt im Schach-Pass gleich. Kein Kind braucht die App.</li>'
        f'<li>Die Kinder brauchen kein Konto. Es gibt keine Werbung und kein Tracking.</li>'
        f'<li>Der Spielstand liegt nur auf dem Gerät. „Geteiltes iPad“ mit wechselnder Anmeldung ist nicht geeignet.</li>'
        f'</ul></div></div>'
        f'<h3>Was zu welchem Treffen passt</h3><table><tr><th>Nr.</th><th>Lektion</th><th>Im Treffen</th></tr>{rows}</table>'
        f'<p class="small">Spielen Sie die Lektion einmal vorher durch. Die Zeiten enthalten ein bis zwei Minuten für '
        f'Erklären, Ruhe und den Weg der Kinder nach vorn.</p>', None)


def sources_page(page, esc, url):
    rows = "".join(f"<tr><td><b>{esc(k)}</b></td><td>{esc(v)}</td></tr>" for k, v in SOURCES)
    shown = url.removeprefix("https://")
    return page(
        f'<div class="head"><h2>Quellen und Hinweise</h2></div>'
        f'<h3>Quellenverzeichnis</h3><p>Gilt für Leitfaden, Kopiervorlagen und Elternbrief.</p><table>{rows}</table>'
        f'<h3>Hinweis zu KI</h3><p>Texte, Rätsel und Zeichnungen dieses Kurses sind mit Unterstützung von KI-Werkzeugen '
        f'entstanden (Claude von Anthropic, Bild-KI von Google). Die Bilder sind Zeichnungen, keine Fotos und keine '
        f'echten Personen. Alle Stellungen und Lösungen wurden mit Schachprogrammen nachgerechnet, die Inhalte wurden '
        f'geprüft.</p>'
        f'<h3>Nutzung</h3><p>Für Ihren eigenen Unterricht und Ihre AG: kopieren, austeilen und an Ihre Gruppe anpassen. '
        f'Es gelten die Nutzungsbedingungen von eduki. Kolleginnen und Kollegen laden sich das Material dort selbst '
        f'kostenlos herunter.</p>'
        f'<h3>Autor</h3>'
        f'<p>Tobias Schudy, ChessLeo Academy. Den Kurs gibt es auch zum Lesen im Browser: <b>{esc(shown)}</b>. '
        f'Erfahrungen aus Ihrer AG sind willkommen, am liebsten als Bewertung auf eduki. Bitte keine Namen oder Daten von '
        f'Kindern nennen.</p>', None)


def rewrite(key, pages, page, esc, C, url):
    """Seiten eines Dokuments umbauen. Reihenfolge im Leitfaden: die App-Seite wandert von 5 nach 28."""
    if key == "leitfaden":
        assert len(pages) == 29
        pages = list(pages)
        toc_old = [("Die App im Treffen", 5), (C.PROLOG["title"], 6)] + [(f"Treffen {m['n']}: {m['short']}", 7 + 3 * i)
                                                 for i, m in enumerate(C.MEETINGS)] + \
                  [("Häufige Situationen", 25), ("Beobachtungsbogen", 26), ("Lösungen der Rätselblätter", 27),
                   ("Wer Lust hat, macht weiter", 28), ("Gut zu wissen für Schulen", 29)]
        toc_new = [(t, p - 1) for t, p in toc_old[1:-1]] + [("Wer möchte: eine App dazu", APP_PAGE),
                                                            ("Quellen und Hinweise", 29)]
        def toc(items):
            return "".join(f"<li>{esc(t)} <span>· Seite {p}</span></li>" for t, p in items)
        pages[0] = edit(pages[0], [
            (toc(toc_old), toc(toc_new), 1),
            ('<li><b>Wer möchte:</b> die App ChessLeo Academy auf einem iPad oder Mac am Beamer. Der Kurs funktioniert '
             'auch ohne App.</li>', '', 1),
            ('<p class="small">Alles kostenlos auf chessleo.de/schach-ag-grundschule.html</p>',
             '<p class="small">Sie brauchen nur Papier, Schachspiele und ein paar Spielsteine, keine App und kein Internet.</p>',
             1)], "Titelseite")
        pages[1] = edit(pages[1], [("<th>App im Treffen</th>", "", 1)] +
                        [(f"<td>{esc(m['app'])}</td>", "", 1) for m in C.MEETINGS] +
                        [(" So ist auch die 1. Klasse in ChessLeo Academy aufgebaut.", "", 1)], "Seite 2")
        pages[2] = edit(pages[2], [
            ("<li>Wer mit der App arbeitet: Gerät, Beamer mit Ton, passender Adapter. Die acht Lektionen der 1. Klasse "
             "einmal selbst durchspielen (zusammen etwa eine Stunde). Das ist zugleich Ihr Schachkurs.</li>",
             "<li>Seite 4 lesen und jede Figur einmal selbst am Brett ziehen. Mehr Vorwissen brauchen Sie nicht.</li>", 1),
            ("<li>Die Lektion des Tages in der App öffnen, Ton prüfen.</li>",
             "<li>„Neues“ einmal selbst am Vorführbrett zeigen.</li>", 1)], "Vorbereitung")
        pages[5] = edit(pages[5], [(f'<p class="small"><b>Mit der App:</b> {esc(C.PROLOG["app"])}</p>', "", 1)], "Prolog")
        for i, m in enumerate(C.MEETINGS):
            a, b = 6 + 3 * i, 7 + 3 * i
            pages[a] = edit(pages[a], [
                (f'<li><b>App:</b> Lektion {esc(m["app"])}. {esc(m["app_plan"])}</li>',
                 f'<li><b>App (freiwillig):</b> siehe Seite {APP_PAGE}.</li>', 1)], f"Treffen {m['n']}")
            pages[b] = edit(pages[b], [
                (f'<p><b>Mit der App:</b> {esc(m["home_app"])}.<br><b>Ohne App:</b> {esc(m["home_paper"])}.</p>',
                 f'<p>{esc(m["home_paper"])}.</p><p class="small">Wer die App hat: {esc(m["home_app"])}.</p>', 1)],
                f"Treffen {m['n']}, zweite Seite")
        body, label, full = pages[27]
        body, n = re.subn(r'<p class="small"><b>In der App:</b> .*?</p>', "", body)
        assert n == len(C.IDEAS), f"Ideen: {n} App-Zeilen"
        ideas = (body, label, full)
        pages = pages[:4] + pages[5:27] + [ideas, app_page(pages, page, esc, C), sources_page(page, esc, url)]
        assert len(pages) == 29
        return pages
    if key == "kopiervorlagen":
        out, cards = [], 0
        for p in pages:
            body, label, full = p
            body, n = re.subn(r'<div class="src">.*?</div>', f'<div class="src">chessleo.de · Schach-AG von ChessLeo Academy · {LICENCE}</div>',
                              body)
            cards += n
            out.append((body, label, full))
        assert cards == len(C.MEETINGS), f"Spielkarten: {cards}"
        return out
    if key == "elternbrief":
        first = edit(pages[0], [
            ("Erst lernen die Kinder etwas Neues, oft mit einer kurzen Lektion am großen Bildschirm. Dann lösen sie ",
             "Erst lernen die Kinder etwas Neues am großen Vorführbrett. Dann lösen sie ", 1),
            ("<li><b>Wer möchte, mit einer App:</b> In der AG nutzen wir ChessLeo Academy (nur für iPhone, iPad und Mac). "
             "Coach Vogel erklärt dort unter anderem die Figuren, und es gibt passende Spiele. Die App ist ein Einmalkauf, "
             "ohne Abo, ohne Werbung und ohne Konto für das Kind.</li>", "", 1),
            ("<p><b>Die App ist kein Muss.</b> Das Rätselblatt zählt genauso. Im Schach-Pass Ihres Kindes wird beides "
             "abgehakt.</p>",
             "<p>Im Schach-Pass Ihres Kindes haken wir das Üben ab. Wer zu Hause schon eine Schach-App für Kinder hat, darf "
             "auch damit üben. Nötig ist sie nicht.</p>", 1)], "Elternbrief 1")
        second = edit(pages[1], [
            ("<li><b>Wer die App besitzt:</b> In ChessLeo Academy geht es mit der 2. Klasse weiter, sobald alle acht "
             "Lektionen der 1. Klasse geschafft sind. Dazu gibt es jeden Tag neue Rätsel.</li>", "", 1)], "Elternbrief 2")
        return [first, second]
    raise SystemExit(f"eduki: unbekanntes Dokument {key}")


# Was in der eduki-Fassung nicht stehen darf: Kaufhinweise, andere Plattformen, die Nutzungsregel der Website.
FORBIDDEN = ["App Store", "Apple School Manager", "Einmalkauf", "Rabatt", "4,99", "gmail", "Weitergeben erlaubt",
             "App am Beamer", "Plan oben", "apps.apple.com"]


def check(texts):
    hits = []
    for key, doc in texts:
        body = re.sub(r"<style.*?</style>|<script.*?</script>", " ", doc, flags=re.S)
        plain = re.sub(r"\s+", " ", re.sub(r"<[^>]+>|data:[^\"')]+", " ", body))
        hits += [f"{key}: „{w}“" for w in FORBIDDEN if w.lower() in plain.lower()]
    return hits
