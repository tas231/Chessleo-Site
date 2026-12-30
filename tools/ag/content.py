"""Texte der Schach-AG (Grundkurs in 6 Treffen). Eine Quelle für Leitfaden, Kopiervorlagen und Webseite.

HARD RULE (13.12.2026): Alle Texte, Merksätze, Spielnamen, Verse und Stellungen sind eigene. Aus anderen Kursen
übernehmen wir nur allgemeine Ideen (Reihenfolge der Figuren, Ablauf einer Stunde, „mit einer Figur Steine
sammeln“). Keine fremden Namen. build_ag.py prüft den fertigen Text gegen eine Sperrliste.

Lehrkraft: Sie-Form. Kinder: Du-Form, Wortschatz der App (Coach Vogel, Leo, Lina, Opa Theo).
Lektions- und Spielnamen genau wie in der App (AcademyHomeView.swift, MiniGamesHubView.swift).
"""

GOALS = [
    "erklären, worum es beim Schach geht und wann man gewonnen hat,",
    "das Brett richtig hinlegen und die Figuren allein aufstellen,",
    "mit allen Figuren richtig ziehen und schlagen,",
    "ein Schach erkennen und den König retten,",
    "Matt und Patt auseinanderhalten (nicht jedes Kind schon sicher, das ist normal),",
    "eine ganze Partie nach den Regeln spielen.",
]

ROUTINE = [
    ("5", "Ankommen", "Bretter hinlegen, Frage vom letzten Mal, Schach-Pass ansehen. Wer früh da ist, rätselt weiter."),
    ("10", "Neues", "App-Lektion am Beamer (höchstens 7 Minuten), dann kurz am Brett. Merksatz an die Tafel."),
    ("8", "Rätseln", "Die Aufgabe des Tages gemeinsam, dann die Rätsel-Runde: acht Rätsel, jedes Paar in seinem Tempo."),
    ("17", "Spielen", "Das Minispiel des Tages, Runden zu 7 Minuten. Sie gehen herum und schauen auf „Geschafft, wenn“."),
    ("5", "Abschluss", "Merksatz wiederholen, Rätselblatt mitgeben, aufräumen."),
]

AG_RULES = [
    "Vor und nach dem Spiel geben wir uns die Hand.",
    "Am Brett sprechen wir leise.",
    "Jeder fasst nur seine eigenen Figuren an.",
]

# Lektionen der 1. Klasse, wie sie in der App heißen
LESSONS = {
    "prolog": "Start hier: Was ist Schach?",
    1: "1. Das Schachbrett & Grundregeln",
    2: "2. Der Turm",
    3: "3. Der Läufer",
    4: "4. Die Dame",
    5: "5. Der König",
    6: "6. Der Springer",
    7: "7. Der Bauer",
    8: "8. Die Rochade",
}

# --- Prolog: eigene Seite vor Treffen 1 (Nutzer, 28.12.2026) ----------------------------------------------------
# Aufbau und Figurensätze wie der Prolog der App (ChessPrologContent.swift). steps: (Teil, was Sie tun, was Sie sagen)

PROLOG = dict(
    title="Prolog: Was ist Schach?",
    intro="So beginnt das erste Treffen: Die Kinder erfahren, worum es geht, bevor sie die erste Figur ziehen. Stellen "
          "Sie vorher auf dem Vorführbrett alle Figuren auf (Bild A). Für Bild B brauchen Sie nur drei Figuren.",
    boards=[("prolog-start", "A: So beginnt jede Partie"), ("prolog-matt", "B: Schachmatt, Weiß hat gewonnen")],
    steps=[
        ("Zwei Königreiche",
         "Bild A zeigen. Ein Kind zeigt auf das weiße Königreich, ein anderes auf das schwarze.",
         "„Schach ist ein Spiel für zwei: Weiß gegen Schwarz. Ihr zieht immer abwechselnd. Weiß fängt an.“"),
        ("Das Team",
         "Die sechs verschiedenen Figuren nacheinander hochhalten und ihren Satz vorlesen (unten). Die Kinder "
         "sprechen die Namen nach.",
         "„Jeder hat 16 Figuren. Es gibt sechs verschiedene, und jede zieht anders.“"),
        ("Das Ziel",
         "Bild B aufbauen. Mit dem Finger vom Turm zum schwarzen König fahren: Der Turm greift ihn an. Dann auf jedes "
         "Kreuz zeigen und fragen: Kann er dorthin? Nein, auch dort wird er angegriffen.",
         "„Gewonnen hat, wer den König des anderen angreift, sodass er nicht mehr entkommen kann. Das heißt Schachmatt. "
         "Alle Figuren schlagen müsst ihr dafür nicht.“"),
        ("Jetzt seid ihr dran",
         "Die drei Fragen stellen (unten). Dann geht es mit „Neues“ weiter.",
         "„Heute lernt ihr zwei Figuren kennen: den Turm und den Läufer. Nach sechs Treffen spielt ihr eine ganze "
         "Partie.“"),
    ],
    team=[
        ("king", "König", 1, "Ich bin die wichtigste Figur. Beschütze mich gut!"),
        ("queen", "Dame", 1, "Ich bin die stärkste Figur im Team!"),
        ("rook", "Turm", 2, "Ich sehe aus wie eine Burg."),
        ("bishop", "Läufer", 2, "Ich flitze gern schräg."),
        ("knight", "Springer", 2, "Ich bin ein Pferd und hüpfe über andere Figuren!"),
        ("pawn", "Bauer", 8, "Wir sind viele und sehr mutig!"),
    ],
    questions=[
        ("Wie viele spielen mit?", "Zwei, Weiß und Schwarz."),
        ("Wer macht den ersten Zug?", "Weiß."),
        ("Wann hat man gewonnen?", "Wenn der König des anderen angegriffen ist und nicht mehr entkommen kann: Schachmatt."),
    ],
    asks=[
        ("„Wird der König geschlagen?“", "Nein. Bei Schachmatt ist die Partie vorbei, er bleibt auf dem Brett."),
        ("„Gewinnt immer jemand?“", "Nein, eine Partie kann auch unentschieden enden. Mehr dazu in Treffen 3."),
    ],
    later="Die Kinder müssen sich noch nichts merken außer dem Ziel. Matt üben sie in Treffen 3, das Aufstellen in Treffen 5.",
    app="Der Prolog „Start hier: Was ist Schach?“ kann diesen Einstieg ersetzen, mit Erklären etwa 4 Minuten.",
)

# --- Die sechs Treffen -----------------------------------------------------------------------------------------
# steps: (Minuten, Phase, was Sie tun, was Sie sagen können)

MEETINGS = [
    dict(
        n=1,
        title="Brett, Turm und Läufer",
        short="Brett, Turm, Läufer",
        piece="rook",
        goal="Die Kinder wissen, wann man gewonnen hat. Das Brett liegt richtig. Turm und Läufer ziehen und schlagen richtig: Keiner springt über andere "
             "Figuren, und eigene Figuren schlägt man nicht.",
        motto=["Rechts unten ist ein helles Feld.", "Der Turm fährt gerade, der Läufer fährt schräg. Keiner springt."],
        material="ein weißer und ein schwarzer Turm, ein weißer und ein schwarzer Läufer, zehn Spielsteine "
                 "(Knöpfe, Münzen oder Muggelsteine)",
        copies="Schach-Pass, Rätsel-Runde 1 und Rätselblatt 1 für jedes Kind, Spielkarte „Sammel-Duell“ für jedes Brett",
        app="„1. Das Schachbrett & Grundregeln“, „2. Der Turm“ und „3. Der Läufer“",
        app_plan="Brett: Schritt 1 („Das 64-Felder-Königreich“) und Schritt 4 („Weiß unten rechts!“), die Schritte "
                 "2 und 3 mit „Weiter“ überspringen. Turm: Schritte 1 und 2. Läufer: Schritt 1, dann die Schritte 2 und 3 "
                 "überspringen, dann Schritt 4 „Sternenjagd“: Ein Kind kommt nach vorn und sammelt mit dem Läufer "
                 "vier Sterne ein. Schritt 5 ist für zu Hause. Zusammen etwa 4 bis 5 Minuten. Auf einem neuen Gerät kommt vorher der Prolog „Was ist "
                 "Schach?“: Er kann den Einstieg am Brett ersetzen, sonst tippen Sie auf „Überspringen“.",
        steps=[
            ("0–4", "Ankommen",
             "Begrüßen, die drei AG-Regeln an die Tafel. Kinder, die schon spielen, werden Ihre Helfer.",
             "„Wer hat schon einmal Schach gespielt oder zugeschaut?“"),
            ("4–8", "Prolog",
             "„Was ist Schach?“ zeigen (steht direkt vor diesem Treffen): zwei Königreiche, das Team, das Ziel.",
             "„Gewonnen hat, wer den König des anderen schachmatt setzt.“"),
            ("8–17", "Neues",
             "App am Beamer (Plan oben). Danach am Brett: Brett so drehen, dass rechts unten ein helles Feld liegt. "
             "Den Turm zeigen: gerade, so weit er will. Dann den Läufer auf ein helles Feld stellen: Ein Kind "
             "fährt mit dem Finger eine Schräge entlang, ein zweites Kind eine andere. Fragen: Welche Farbe haben "
             "alle Felder? Merksatz an die Tafel.",
             "„Fahrt mit dem Finger Feld für Feld. Steht etwas im Weg, ist dort Schluss. Steht dort ein Gegner, "
             "darf man ihn schlagen.“"),
            ("17–24", "Rätseln",
             "Bild A (Turm-Felder) zu zweit am Brett nachstellen oder auf dem Blatt anmalen. Bild B (Läufer-Felder) "
             "am Vorführbrett: Die Paare legen auf jedes Feld, das der Läufer erreicht, einen Spielstein. Gemeinsam "
             "auflösen. Dann Rätsel-Runde 1 zu zweit, jedes Paar in seinem Tempo.",
             "„Welche Felder erreicht der Turm? Und der Läufer: Welche Farbe haben alle seine Felder?“"),
            ("24–40", "Spielen",
             "Sammel-Duell erklären (Spielkarte), vormachen, spielen lassen. Sind alle Steine weg oder 7 Minuten um: zählen, dann Farben tauschen. "
             "Herumgehen und auf Springen über Figuren achten.",
             "„Wer auf einem Stein landet, nimmt ihn. Wer am Ende mehr Steine hat, gewinnt.“"),
            ("40–45", "Abschluss",
             "Merksatz gemeinsam sprechen. Schach-Pass und Rätselblatt 1 austeilen. Figuren zählen und einräumen.",
             "„Zu Hause: Rätselblatt 1 oder in der App die Lektion Turm oder Läufer. Beides zählt im Schach-Pass.“"),
        ],
        task=dict(
            board="t1-turm-felder", board2="t1-laeufer-felder",
            solution_board="t1-turm-felder-loesung", solution_board2="t1-laeufer-felder-loesung",
            question="A: Welche Felder erreicht der Turm? Was kann er schlagen? B: Dasselbe für den Läufer. Welche "
                     "Farbe haben alle seine Felder?",
            solution="A: Acht Felder (grüne Punkte) und den Springer (roter Kreis). Nach oben bremst der eigene "
                     "Bauer, denn eigene Figuren schlägt man nicht. B: Sechs Felder und den Springer. Alle Felder "
                     "sind hell, wie das Feld des Läufers.",
        ),
        game=dict(
            name="Sammel-Duell", board="spiel-sammel-duell",
            setup="Jedes Kind hat einen Turm und einen Läufer. Zehn Spielsteine liegen wie auf dem Bild.",
            rules=["Weiß beginnt, dann wird abgewechselt. Jeder Zug ist ein Zug mit dem Turm oder mit dem Läufer.",
                   "Steine sind wie Figuren: Man fährt nicht über sie hinweg. Wer auf einem Stein landet, nimmt ihn.",
                   "Die Figur des anderen Kindes darf man schlagen. Sie ist dann für diese Runde vom Brett.",
                   "Sind alle Steine weg oder sind 7 Minuten um, wird gezählt. Dann Farben tauschen."],
            win="Wer mehr Steine hat.",
        ),
        mistakes=[
            ("Das Brett liegt falsch herum (rechts unten dunkel).",
             "„Rechts unten hell“ – die Kinder prüfen gegenseitig."),
            ("Turm oder Läufer springen über eine Figur.",
             "Mit dem Finger Feld für Feld fahren lassen. Wo etwas steht, ist Schluss."),
            ("Der Läufer wechselt die Farbe.",
             "„Steht er auf Hell, bleibt er auf Hell.“ Auf die Feldfarbe zeigen lassen."),
            ("Ein Kind schlägt eine eigene Figur.",
             "Eigene Figuren sind Freunde. Freunde schlägt man nicht."),
        ],
        fast="Die Rätsel-Runde 1 bis zum Knobelstern. Dann einen eigenen Schleichweg für das Nachbarpaar erfinden.",
        stuck="Mit nur einer Figur spielen: erst nur Türme, in der zweiten Runde nur Läufer.",
        done="Das Kind weiß, wann man gewonnen hat, legt das Brett richtig hin und zieht Turm und Läufer, ohne zu springen.",
        home_app="Lektion 2 „Der Turm“ oder 3 „Der Läufer“, dazu ein Spiel aus der Arena: Turm-Münzrausch oder "
                 "Läufer-Labyrinth. Wer die App neu hat, beginnt mit „Start hier: Was ist Schach?“",
        home_paper="Rätselblatt 1 und offene Rätsel",
        tight="Brett-Lektion nur Schritt 4, ohne Sternenjagd. Bild B gemeinsam am Vorführbrett.",
    ),
    dict(
        n=2,
        title="Die Dame und was die Figuren wert sind",
        short="Dame, Figurenwerte",
        piece="queen",
        goal="Die Dame zieht wie Turm und Läufer zusammen. Die Kinder kennen die Werte der Figuren und fragen vor dem "
             "Schlagen: „Kann mich jemand zurückschlagen?“",
        motto=["Die Dame kann alles, was Turm und Läufer können.", "Vor dem Schlagen schauen: Wer schlägt zurück?"],
        material="Turm, Läufer und Dame für jede Seite",
        copies="Rätsel-Runde 2 und Rätselblatt 2 für jedes Kind, Spielkarte „Beutejagd“ für jedes Brett",
        app="„4. Die Dame“",
        app_plan="Schritte 1 bis 3: die Superkraft, der Wert von 9 Punkten und der Geleitschutz. Etwa 3 bis 4 Minuten.",
        steps=[
            ("0–5", "Ankommen",
             "Bretter hinlegen. Rätselblatt 1 kurz auflösen, Schach-Pass abhaken. Wiederholen mit den Armen: Alle "
             "zeigen, wie der Turm fährt (gerade) und wie der Läufer fährt (schräg).",
             "„Zeigt mit beiden Armen: Wie fährt der Turm? Und der Läufer?“"),
            ("5–15", "Neues",
             "App am Beamer (Plan oben). Am Brett die Werte als Treppe aufstellen: Bauer, Springer und Läufer, Turm, "
             "Dame. Werte an die Tafel.",
             "„Die Dame ist 9 Punkte wert, fast so viel wie zwei Türme. Darum passen wir gut auf sie auf.“"),
            ("15–23", "Rätseln",
             "Aufgabe aus Rätselblatt 2 (Welche Beute ist frei?) am Brett nachstellen. Auflösen und den Merksatz "
             "sprechen. Dann Rätsel-Runde 2 zu zweit.",
             "„Die Dame kann zwei Figuren schlagen. Bei welcher schlägt niemand zurück?“"),
            ("23–40", "Spielen",
             "Beutejagd erklären (Spielkarte). Nach 7 Minuten zählen, dann Farben tauschen. Beim Herumgehen fragen: "
             "„Kann dich jemand zurückschlagen?“",
             "„Geschlagene Figuren legt ihr neben das Brett. Am Ende zählt ihr die Punkte.“"),
            ("40–45", "Abschluss",
             "Werte gemeinsam aufsagen. Rätselblatt 2 austeilen, aufräumen.",
             "„Zu Hause: Rätselblatt 2 oder in der App die Lektion Dame und die Figuren-Jagd.“"),
        ],
        task=dict(
            board="t2-aufgabe", solution_board="t2-aufgabe-loesung",
            question="Die weiße Dame kann zwei Figuren schlagen. Welche ist freie Beute?",
            solution="Der Turm. Ihn beschützt niemand. Den Springer beschützen Läufer und Turm: Schlägt die Dame ihn, "
                     "wird sie geschlagen. Dann gibt Weiß 9 Punkte für 3 Punkte.",
        ),
        game=dict(
            name="Beutejagd", board="spiel-beutejagd",
            setup="Jede Seite hat Turm, Läufer und Dame wie auf dem Bild.",
            rules=["Weiß beginnt, dann wird abgewechselt. Schlagen ist erlaubt.",
                   "Geschlagene Figuren kommen neben das Brett.",
                   "Nach 7 Minuten oder wenn eine Seite keine Figur mehr hat, wird gezählt: Turm 5, Läufer 3, "
                   "Dame 9.",
                   "Dann Farben tauschen."],
            win="Wer mehr Punkte geschlagen hat.",
        ),
        mistakes=[
            ("Die Dame schlägt alles, was sie erreicht, und geht verloren.",
             "Vor jedem Schlagen fragen: „Wer schlägt zurück?“ Mit dem Finger die Wege der Gegner abfahren."),
            ("Die Dame zieht nur gerade oder nur schräg.",
             "„Sie ist Turm und Läufer in einer Figur.“"),
            ("Die Werte werden verwechselt.",
             "Werte stehen auf der Spielkarte. Die Treppe aus Figuren stehen lassen."),
        ],
        fast="Die Rätsel-Runde 2 bis zum Knobelstern (acht Damen). Oder Rätselblatt 2, Aufgabe 2.",
        stuck="Beutejagd zuerst nur mit Turm und Läufer, die Dame kommt in der zweiten Runde dazu.",
        done="Das Kind zieht die Dame richtig und fragt vor dem Schlagen, ob jemand zurückschlagen kann.",
        home_app="Lektion 4 „Die Dame“, Arena: Figuren-Jagd",
        home_paper="Rätselblatt 2 und offene Rätsel",
        tight="Aus der App nur die Schritte 1 und 2. Die Rätsel-Runde wird Hausaufgabe.",
    ),
    dict(
        n=3,
        title="Der König: Schach, Matt und Patt",
        short="König, Schach, Matt, Patt",
        piece="king",
        goal="Der König zieht ein Feld in jede Richtung. Er zieht nie auf ein angegriffenes Feld. Die Kinder erkennen "
             "Schach und kennen die drei Auswege. Matt heißt: Schach und kein Ausweg. Patt heißt: kein Schach, aber "
             "auch kein Zug.",
        motto=["Opa Theos drei Notausgänge: Weglaufen, Blockieren, Schlagen.",
               "Matt: Schach und kein Ausweg. Patt: kein Schach und kein Zug."],
        material="weißer König, weiße Dame, zwei weiße Türme, schwarzer König, ein Zettel für die Strichliste",
        copies="Rätsel-Runde 3 und Rätselblatt 3 (beidseitig) für jedes Kind, Spielkarte „Königsjagd“ für jedes Brett",
        app="„5. Der König“",
        app_plan="Schritte 1 bis 3: die Gangart, die goldene Regel und Opa Theos drei Notausgänge. In Schritt 3 kommt "
                 "ein Kind nach vorn und rettet den König. Etwa 3 bis 4 Minuten. Matt und Patt zeigen Sie danach am Brett.",
        steps=[
            ("0–5", "Ankommen",
             "Rätselblatt 2 auflösen, Schach-Pass abhaken. Frage: Was ist die Dame wert? Und wer schlägt zurück?",
             "„Wer hat zu Hause eine freie Beute gefunden?“"),
            ("5–15", "Neues",
             "App am Beamer (Plan oben). Dann am Brett Bild A (Matt) und Bild B (Patt) aus Rätselblatt 3 aufbauen "
             "oder an die Tafel malen. Erklären: Den König schlägt man nie. Wenn er nicht mehr entkommen kann, ist "
             "das Spiel vorbei.",
             "„Steht der König im Schach? Kann er weglaufen? Kann jemand blockieren? Kann jemand den Angreifer "
             "schlagen? Dreimal nein heißt Matt.“"),
            ("15–23", "Rätseln",
             "Rätselblatt 3, Aufgabe 1: Matt oder Patt? Die Kinder zeigen mit dem Daumen: hoch für Matt, zur Seite "
             "für Patt. Dann Rätsel-Runde 3 zu zweit.",
             "„Steht er im Schach? Das ist immer die erste Frage.“"),
            ("23–40", "Spielen",
             "Königsjagd erklären (Spielkarte). Ein Kind zählt die Züge von Weiß mit Strichen. Nach jeder Runde "
             "tauschen.",
             "„Weiß hat 10 Züge, um matt zu setzen. Aber Vorsicht: Patt ist ein Sieg für Schwarz!“"),
            ("40–45", "Abschluss",
             "Die drei Notausgänge gemeinsam aufsagen. Rätselblatt 3 austeilen.",
             "„Zu Hause: Rätselblatt 3 oder die ganze König-Lektion mit den Minispielen.“"),
        ],
        task=dict(
            board="t3-matt", board2="t3-patt",
            question="Schwarz ist am Zug. Bild A und Bild B: Matt oder Patt?",
            solution="A ist Matt: Die Dame gibt Schach. Der schwarze König kann nicht weglaufen (alle Nachbarfelder "
                     "sind angegriffen), niemand kann blockieren, und die Dame schlagen geht nicht, weil der weiße "
                     "König sie beschützt. B ist Patt: Kein Schach, aber der schwarze König hat kein freies Feld. "
                     "Unentschieden.",
        ),
        game=dict(
            name="Königsjagd", board="spiel-koenigsjagd",
            setup="Weiß hat König, Dame und zwei Türme. Schwarz hat nur den König.",
            rules=["Weiß beginnt. Weiß hat 10 Züge, um den schwarzen König matt zu setzen.",
                   "Ein anderes Kind zählt die weißen Züge mit Strichen.",
                   "Schwarz darf ungeschützte Figuren schlagen.",
                   "Patt oder 10 Züge ohne Matt: Schwarz gewinnt. Dann Farben tauschen."],
            win="Weiß bei Matt, sonst Schwarz.",
        ),
        mistakes=[
            ("„Der König kann nicht ziehen, also ist es Matt.“",
             "Erste Frage: Steht er im Schach? Ohne Schach ist es kein Matt."),
            ("Ein König wird geschlagen.",
             "Den König schlägt man nie. Wer ihn angreift, sagt „Schach“, und der andere muss ihn retten."),
            ("Die Könige stehen nebeneinander.",
             "Das geht nie: Sie würden sich gegenseitig angreifen."),
            ("Ein Schach wird übersehen.",
             "In der AG darf man „Schach“ sagen. Das hilft beiden."),
        ],
        fast="Die Rätsel-Runde 3 bis zum Knobelstern. Oder am Brett: Weißer König f7, weiße Dame g5, schwarzer König h8, Weiß am Zug. Es gibt fünf Züge, die matt "
             "setzen, und zwei, die Patt machen. Wer findet sie? (Lösung im Leitfaden bei den Lösungen.)",
        stuck="Königsjagd mit mehr Zügen (15 statt 10) oder gemeinsam mit einem Helferkind.",
        done="Das Kind zeigt bei einem Schach einen Ausweg und erklärt Matt und Patt mit eigenen Worten. Nicht jedes "
             "Kind schafft das schon, in Treffen 4 kommt Matt noch einmal.",
        home_app="Lektion 5 „Der König“ ganz, dazu Arena: Matt-Detektiv oder Patt-Falle",
        home_paper="Rätselblatt 3 und offene Rätsel",
        tight="Rätseln nur mit Bild A und B, die Rätsel-Runde geht mit nach Hause. Königsjagd nur eine Runde je Farbe.",
    ),
    dict(
        n=4,
        title="Der Springer",
        short="Springer",
        piece="knight",
        goal="Der Springer zieht im L: zwei Felder gerade und eins zur Seite. Er springt über andere Figuren und "
             "landet nie auf einem Nachbarfeld. Matt wird ein zweites Mal geübt.",
        motto=["Der Springer hüpft im L, über alle hinweg.", "Er landet immer auf der anderen Farbe."],
        material="ein weißer und ein schwarzer Springer, zehn Spielsteine",
        copies="Rätsel-Runde 4 und Rätselblatt 4 für jedes Kind, Spielkarte „Springer-Sammeln“ für jedes Brett",
        app="„6. Der Springer“",
        app_plan="Schritte 1 bis 3: das magische L, Schlagen beim Landen und das Rand-Problem. Etwa 3 Minuten.",
        steps=[
            ("0–5", "Ankommen",
             "Rätselblatt 3 auflösen, Schach-Pass abhaken. Wiederholen: die Bilder D und E aus Rätselblatt 3 am "
             "Brett aufbauen. Matt oder Patt?",
             "„Erste Frage: Steht der König im Schach?“"),
            ("5–15", "Neues",
             "App am Beamer (Plan oben). Am Brett einen Springer in die Mitte stellen und die acht Felder mit "
             "Steinen markieren lassen. Dann in die Ecke: nur zwei Felder.",
             "„Zwei gerade, eins zur Seite. Schaut auf die Farbe: Von Hell springt er immer auf Dunkel.“"),
            ("15–23", "Rätseln",
             "Rätselblatt 4, Aufgabe 1: Was kann der Springer schlagen? Am Brett nachstellen. Dann Rätsel-Runde 4 zu "
             "zweit.",
             "„Die Dame steht direkt neben dem Springer. Kann er sie schlagen?“"),
            ("23–40", "Spielen",
             "Springer-Sammeln erklären (Spielkarte). Zwei Runden mit Farbwechsel, je höchstens 7 Minuten. Gut zu wissen: Beide Springer "
             "starten auf hellen Feldern. Darum kann nur Schwarz den weißen Springer schlagen, Weiß nie. Mit dem "
             "Farbwechsel ist jedes Kind einmal Jäger. Schnelle Paare spielen danach Königsjagd.",
             "„Sammelt die Steine. Schwarz darf Jagd auf den weißen Springer machen. Weiß, pass auf, wohin der "
             "schwarze Springer springen kann!“"),
            ("40–45", "Abschluss",
             "Merksatz sprechen. Rätselblatt 4 austeilen.",
             "„Zu Hause: Rätselblatt 4 oder in der App die Springer-Lektion und den Springer-Parcours.“"),
        ],
        task=dict(
            board="t4-aufgabe", solution_board="t4-aufgabe-loesung",
            question="Was kann der weiße Springer schlagen? Was lohnt sich am meisten?",
            solution="Er kann den Springer und den Turm schlagen (rote Kreise). Auf die Felder von Dame, Läufer "
                     "und Bauer springt er nicht. Am meisten lohnt der Turm: Er ist 5 Punkte "
                     "wert, und niemand schlägt zurück. Den Springer beschützt die Dame.",
        ),
        game=dict(
            name="Springer-Sammeln", board="spiel-springer",
            setup="Jedes Kind hat einen Springer. Zehn Spielsteine liegen wie auf dem Bild.",
            rules=["Weiß beginnt, dann wird abgewechselt.",
                   "Der Springer springt über Steine hinweg. Wer auf einem Stein landet, nimmt ihn.",
                   "Wer den anderen Springer schlägt, gewinnt sofort. Das kann nur Schwarz. Knobelt: Warum?",
                   "Sind alle Steine weg oder sind 7 Minuten um, wird gezählt. Dann Farben tauschen."],
            win="Wer den anderen Springer schlägt, sonst wer mehr Steine hat.",
        ),
        mistakes=[
            ("Der Springer landet auf einem Nachbarfeld.",
             "Laut zählen: „Eins, zwei – und zur Seite.“"),
            ("Der Springer zieht nur zwei Felder geradeaus.",
             "Das L muss einen Knick haben."),
            ("Er schlägt die Figur, über die er springt.",
             "Geschlagen wird nur, wo er landet."),
        ],
        fast="Knobelfrage: Warum kann Weiß beim Springer-Sammeln den schwarzen Springer nie schlagen? (Ist Weiß am "
             "Zug, stehen beide Springer auf derselben Farbe. Der weiße Springer landet aber immer auf der anderen.) "
             "Oder die Rätsel-Runde 4 bis zum Knobelstern.",
        stuck="Springer-Sammeln ohne den zweiten Springer: Wer sammelt alle Steine in den wenigsten Zügen?",
        done="Das Kind zeigt alle acht Felder, die ein Springer in der Brettmitte erreicht.",
        home_app="Lektion 6 „Der Springer“, Arena: Springer-Parcours",
        home_paper="Rätselblatt 4 und offene Rätsel",
        tight="Wiederholung nur mit einer Frage. Springer-Sammeln nur eine Runde je Farbe.",
    ),
    dict(
        n=5,
        title="Der Bauer und die Grundstellung",
        short="Bauer, Grundstellung",
        piece="pawn",
        goal="Der Bauer zieht ein Feld geradeaus, beim ersten Zug auch zwei. Er schlägt schräg nach vorn und zieht "
             "nie zurück. Auf der letzten Reihe wird er umgewandelt. Die Kinder stellen alle Figuren allein auf.",
        motto=["Der Bauer geht geradeaus und schlägt schräg.", "Die Dame steht auf ihrer Farbe."],
        material="ein ganzes Schachspiel",
        copies="Rätsel-Runde 5 und Rätselblatt 5 für jedes Kind, Spielkarte „Bauern-Krieg“ für jedes Brett",
        app="„7. Der Bauer“",
        app_plan="Schritte 1 bis 5. Hier ist jeder Schritt eine kleine Aufgabe mit einem Zug: Fünf Kinder kommen "
                 "nacheinander nach vorn. Schritt 4 zeigt das Schlagen im Vorbeigehen, einen seltenen Sondertrick: "
                 "Das Kind tippt den Schlag, den Coach Vogel zeigt. Üben müssen Sie ihn im Grundkurs nicht. Etwa "
                 "6 bis 7 Minuten.",
        steps=[
            ("0–5", "Ankommen",
             "Rätselblatt 4 auflösen, Schach-Pass abhaken. Frage: Wie springt der Springer? Zwei Kinder zeigen es am "
             "Brett.",
             "„Wo landet ein Springer, der auf Hell steht?“"),
            ("5–15", "Neues",
             "App am Beamer (Plan oben). Dann am Brett die Grundstellung vormachen: Türme in die Ecken, daneben die "
             "Springer, dann die Läufer. Die Dame auf ihre Farbe, der König daneben. Davor acht Bauern.",
             "„Die weiße Dame steht auf Hell, die schwarze auf Dunkel. Jede Dame steht auf ihrer Farbe.“"),
            ("15–23", "Rätseln",
             "Rätselblatt 5, Aufgabe 1: Was darf der Bauer schlagen? Am Brett nachstellen. Dann Rätsel-Runde 5 zu "
             "zweit.",
             "„Der Bauer zieht geradeaus. Aber schlagen? Nur schräg nach vorn.“"),
            ("23–40", "Spielen",
             "Bauern-Krieg erklären (Spielkarte), 12 Minuten. Danach Aufbau-Wettlauf: Jedes Paar baut alle "
             "Figuren auf, das Nachbarpaar prüft.",
             "„Wer zuerst einen Bauern auf die letzte Reihe bringt, gewinnt. Und wer nicht mehr ziehen kann, "
             "verliert.“"),
            ("40–45", "Abschluss",
             "Merksätze sprechen. Rätselblatt 5 austeilen. Ankündigen: Nächstes Mal die erste ganze Partie.",
             "„Zu Hause: Rätselblatt 5 oder die Bauern-Lektion. Spielt Bauern-Krieg mit euren Eltern!“"),
        ],
        task=dict(
            board="t5-aufgabe", solution_board="t5-aufgabe-loesung",
            question="Was kann der weiße Bauer schlagen? Kann er geradeaus ziehen? Und was schlägt der Springer?",
            solution="Der Bauer schlägt schräg den schwarzen Bauern links vor ihm. Geradeaus kann er nicht: Dort steht "
                     "ein Bauer, und geradeaus schlägt ein Bauer nie. Der Springer schlägt den Läufer.",
        ),
        game=dict(
            name="Bauern-Krieg", board="spiel-bauern-krieg",
            setup="Nur die 16 Bauern stehen auf ihren Startfeldern.",
            rules=["Weiß beginnt, dann wird abgewechselt. Die Bauern ziehen und schlagen wie immer. Schlagen im "
                   "Vorbeigehen lassen wir hier weg.",
                   "Wer zuerst einen Bauern auf die letzte Reihe bringt, gewinnt.",
                   "Wer alle Bauern des anderen schlägt, gewinnt auch.",
                   "Wer am Zug ist und nicht ziehen kann, verliert."],
            win="Wer zuerst durchkommt, alle Bauern schlägt oder den anderen festsetzt.",
        ),
        mistakes=[
            ("Der Bauer schlägt geradeaus.",
             "Geradeaus zieht er, schräg schlägt er. Mit zwei Fingern ein V nach vorn zeigen."),
            ("Der Bauer zieht zurück oder zur Seite.",
             "Bauern gehen nur nach vorn."),
            ("Ein Bauer macht später noch einmal zwei Schritte.",
             "Zwei Schritte gehen nur beim allerersten Zug dieses Bauern."),
            ("Beim Aufbau stehen Dame und König vertauscht.",
             "„Die Dame steht auf ihrer Farbe.“"),
        ],
        fast="Der Knobelstern der Rätsel-Runde 5 (Durchbruch). Oder Aufbau gegen die Uhr: Wer baut in einer Minute "
             "fehlerfrei auf?",
        stuck="Bauern-Krieg mit vier Bauern je Seite (zum Beispiel nur auf den vier mittleren Linien).",
        done="Das Kind baut allein richtig auf und zieht und schlägt mit dem Bauern richtig.",
        home_app="Lektion 7 „Der Bauer“ ganz, dazu Arena: Bauer zur Krone oder Der Bauern-Krieg",
        home_paper="Rätselblatt 5, offene Rätsel, Bauern-Krieg zu Hause spielen",
        tight="Aufbau-Wettlauf fällt weg, die Grundstellung kommt in Treffen 6 noch einmal. Die Rätsel-Runde geht mit "
              "nach Hause.",
    ),
    dict(
        n=6,
        title="Rochade und die erste ganze Partie",
        short="Rochade, ganze Partie",
        piece="king",
        goal="Die Kinder kennen die Rochade und spielen eine ganze Partie nach den Regeln, zu Ende oder bis zum "
             "Zählen.",
        motto=["Rochade: Der König zieht zwei Felder zum Turm, der Turm springt über ihn.",
               "Berührt – geführt."],
        material="ein ganzes Schachspiel",
        copies="Rätsel-Runde 6, Rätselblatt 6 und Elternbrief, Seite 2 („Wer Lust hat, macht weiter“) für jedes Kind, Regelkarte für "
               "jedes Brett, Urkunde für jedes Kind (vorher Namen eintragen)",
        app="„8. Die Rochade“",
        app_plan="Bis einschließlich Rochade-Quiz: die Burg, „Ab in die Burg!“ (drei Kinder rochieren nacheinander), "
                 "die drei Gesetze und das Quiz mit fünf Ja/Nein-Fragen, die alle laut beantworten. Etwa 6 bis 7 Minuten. Das "
                 "letzte Minispiel „Welche Seite ist frei?“ ist für zu Hause.",
        timing=[
            ("3", "Schnell-Quiz: fünf Fragen aus den Treffen 1 bis 5, die Kinder antworten mit Daumen oder im Chor."),
            ("7", "App „8. Die Rochade“ am Beamer, bis einschließlich Rochade-Quiz."),
            ("3", "Rochade-Aufgabe am Vorführbrett (unten)."),
            ("3", "Regelkarte vorlesen: Hand geben, Weiß beginnt, berührt – geführt, ein unmöglicher Zug wird "
                  "zurückgenommen, bei Streit Hand heben."),
            ("22", "Ganze Partie. Nach 10 Minuten kurz anhalten: Wer hat schon rochiert? Steht jemand im Schach? "
                   "Am Ende werden offene Partien gezählt (Figurenwerte)."),
            ("7", "Schach-Pass ansehen, Urkunden überreichen, Elternbrief Seite 2 („Wer Lust hat, macht weiter“) "
                  "mitgeben."),
        ],
        quiz=[
            ("Welche Farbe hat das Feld rechts unten?", "Hell."),
            ("Welche Figur ist 9 Punkte wert?", "Die Dame."),
            ("Was heißt Matt?", "Schach, und es gibt keinen Ausweg."),
            ("Darf der Springer über Figuren springen?", "Ja, als einzige Figur."),
            ("Wie schlägt der Bauer?", "Schräg nach vorn."),
        ],
        steps=[
            ("0–3", "Schnell-Quiz", "Fünf Fragen (unten), die Kinder antworten im Chor oder mit dem Daumen.",
             "„Daumen hoch, wenn ihr es wisst!“"),
            ("3–10", "Neues", "App „8. Die Rochade“ am Beamer bis einschließlich Rochade-Quiz (Plan oben). Bei „Ab in die Burg!“ kommen drei Kinder nach vorn, beim Quiz antworten alle laut mit Ja oder Nein.",
             "„Der König zieht zwei Felder zum Turm, und der Turm springt über ihn.“"),
            ("10–13", "Ausprobieren", "Die Rochade-Aufgabe (unten) am Vorführbrett aufbauen. Die Kinder zeigen mit "
             "dem Daumen: Darf Weiß kurz rochieren? Und lang?",
             "„Schaut auf das Feld, über das der König laufen muss. Greift es jemand an?“"),
            ("13–16", "Regeln", "Regelkarte vorlesen, eine Karte je Brett.",
             "„Berührt – geführt: Wer eine eigene Figur anfasst, zieht mit ihr. Wer einen unmöglichen Zug macht, "
             "nimmt ihn zurück und zieht neu.“"),
            ("16–38", "Spielen",
             "Ganze Partie. Nach 10 Minuten „Hände weg vom Brett!“ und zwei Fragen. Danach weiterspielen. Bei "
             "Minute 38 offene Partien zählen. Wer früh fertig ist, nimmt sich die Rätsel-Runde 6.",
             "„Wer hat schon rochiert? Steht gerade ein König im Schach?“"),
            ("38–45", "Abschluss", "Schach-Pass ansehen, Urkunden überreichen, Elternbrief Seite 2 mitgeben.",
             "„Ihr kennt jetzt alle Regeln. Wer Lust hat, macht weiter!“"),
        ],
        task=dict(
            board="t6-aufgabe", label="Ausprobieren am Vorführbrett (3 Minuten)",
            question="Weiß ist am Zug. Darf Weiß kurz rochieren (zum Turm rechts)? Darf Weiß lang rochieren (zum Turm "
                     "links)?",
            solution="Lang ja. Kurz nein: Der König müsste über das Feld neben sich ziehen, und das greift der schwarze "
                     "Läufer an. Über ein angegriffenes Feld darf der König bei der Rochade nicht ziehen.",
        ),
        game=dict(
            name="Die erste ganze Partie", board="spiel-aufbau",
            setup="Alle Figuren in der Grundstellung. Die Dame steht auf ihrer Farbe.",
            rules=["Vorher und nachher Hand geben. Weiß beginnt.",
                   "Berührt – geführt: Wer eine eigene Figur anfasst, zieht mit ihr.",
                   "Ein unmöglicher Zug wird zurückgenommen, dann zieht man neu.",
                   "Bei Streit: Hand heben, die Leitung kommt."],
            win="Wer matt setzt. Ist die Zeit um, zählen die Figurenwerte.",
        ),
        mistakes=[
            ("Die Rochade mit dem Turm zuerst.",
             "Zuerst der König, dann der Turm. So ist es eindeutig eine Rochade."),
            ("Rochade, obwohl der König schon gezogen hat.",
             "Rochade geht nur, wenn König und Turm noch nicht gezogen haben."),
            ("Die Partie endet in Streit.",
             "Hand heben lassen, Stellung gemeinsam ansehen, unmöglichen Zug zurücknehmen."),
        ],
        fast="Zweite Partie mit vertauschten Farben, oder die Rätsel-Runde 6.",
        stuck="Ein Helferkind setzt sich dazu und fragt vor jedem Zug: „Steht etwas ungeschützt?“",
        done="Das Kind baut allein auf und spielt eine Partie zu Ende oder bis zum Zählen.",
        home_app="Lektion 8 „Die Rochade“ ganz (mit „Welche Seite ist frei?“), dazu Räuberschach in der Arena oder "
                 "Freies Spiel gegen Leo",
        home_paper="Rätselblatt 6 und die Rätsel-Runde 6",
        tight="Das Quiz fällt weg, die Rochade-Aufgabe wird Hausaufgabe (Rätselblatt 6, Aufgabe 1). Die Partie hat "
             "Vorrang.",
    ),
]

# --- Rätselblätter (Kopiervorlagen) ----------------------------------------------------------------------------
# Jede Aufgabe: where ("treffen" oder "zuhause"), text, boards (Liste), answer (Lösung für den Leitfaden),
# line (Antwortlinie anzeigen)

WORKSHEETS = {
    1: dict(
        title="Turm und Läufer",
        coach="Coach Vogel sagt: Der Turm fährt gerade, der Läufer schräg. Und keiner springt!",
        tasks=[
            dict(where="treffen", text="Male alle Felder an, auf die der Turm ziehen kann. Kreise ein, was er "
                                       "schlagen kann.",
                 boards=["t1-turm-felder"], answer="Acht Felder, je zwei nach oben, unten, links und rechts. Nach oben "
                 "bremst ihn der eigene Bauer. Schlagen kann er den Springer."),
            dict(where="zuhause", text="Was kann der weiße Turm schlagen? Was der weiße Läufer? Kreise ein.",
                 boards=["t1-aufgabe"], answer="Der Turm schlägt den Springer (der schwarze Turm dahinter ist "
                 "verdeckt). Der Läufer schlägt den Bauern ganz links."),
            dict(where="zuhause", text="Der Läufer will zum Stern. Der eigene Bauer steht im Weg. Wie kommt er in zwei "
                                       "Zügen hin? Male den Weg ein.",
                 boards=["t1-laeufer-weg"], answer="Erst ganz nach links unten an den Rand, dann quer hinauf zum Stern "
                 "(c1–a3–f8). Der andere Weg ist durch den Bauern versperrt."),
            dict(where="zuhause", text="Wer bin ich?\n„Ich fahre nur gerade: vor, zurück, zur Seite,\nich mag lange "
                                       "Wege und viel freie Weite.“",
                 line=True, answer="Der Turm."),
        ],
    ),
    2: dict(
        title="Die Dame",
        coach="Coach Vogel fragt: Kann dich jemand zurückschlagen?",
        tasks=[
            dict(where="treffen", text="Die Dame kann zwei Figuren schlagen. Kreise die freie Beute ein. Streiche die "
                                       "Falle durch.",
                 boards=["t2-aufgabe"], answer="Freie Beute ist der Turm. Der Springer ist eine Falle: Läufer und Turm "
                 "beschützen ihn."),
            dict(where="zuhause", text="Die Dame kann drei Figuren schlagen. Nur eine ist freie Beute. Welche?",
                 boards=["t2-freie-beute"], answer="Der Läufer in der Mitte. Den Turm beschützt der Läufer ganz "
                 "links, den Läufer rechts beschützt der Turm oben."),
            dict(where="zuhause", text="Leo hat einen Turm und einen Läufer geschlagen. Lina hat die Dame geschlagen. "
                                       "Wer hat mehr Punkte?",
                 line=True, answer="Lina: Die Dame ist 9 Punkte wert. Leo hat 5 + 3 = 8."),
            dict(where="zuhause", text="Wer bin ich?\n„Ich fahre wie der Turm und wie der Läufer dazu,\nich bin am "
                                       "meisten wert, das weißt du im Nu.“",
                 line=True, answer="Die Dame."),
        ],
    ),
    3: dict(
        title="Schach, Matt und Patt",
        coach="Opa Theo erinnert dich: Weglaufen, Blockieren, Schlagen!",
        tasks=[
            dict(where="treffen", text="Schwarz ist am Zug. Matt oder Patt? Schreib es unter das Bild.",
                 boards=["t3-matt", "t3-patt"], labels=["A", "B"], line=True,
                 answer="A ist Matt. B ist Patt."),
            dict(where="zuhause", text="Schwarz ist am Zug. Matt, Patt oder nur Schach?",
                 boards=["t3-c", "t3-d", "t3-e"], labels=["C", "D", "E"], line=True,
                 answer="C ist nur Schach: Der König kann aus der Reihe des Turms heraus "
                 "weglaufen. D ist Matt. E ist Patt."),
            dict(where="zuhause", newpage=True, text="Der schwarze König steht im Schach. Male alle Felder an, auf "
                                                    "die er fliehen kann.",
                 boards=["t3-flucht"], answer="Sechs Felder: je drei links und rechts von ihm. Nach oben und unten "
                 "geht es nicht, dort reicht der Turm hin."),
            dict(where="zuhause", text="Wer bin ich?\n„Ich gehe nur ein Feld, doch dafür überallhin,\nund kann "
                                       "ich nicht mehr fliehen, ist das Spiel dahin.“",
                 line=True, answer="Der König."),
            dict(where="zuhause", text="Weiß ist am Zug. Setze in einem Zug matt! Male den Zug als Pfeil ein.",
                 boards=["t3-matt1-a", "t3-matt1-b"], labels=["F", "G"],
                 answer="F: Der Turm zieht ganz nach oben (Tb8#). G: Die Dame zieht ganz nach oben (Dd8#)."),
        ],
    ),
    4: dict(
        title="Der Springer",
        coach="Coach Vogel sagt: Zwei gerade, eins zur Seite – und hopp!",
        tasks=[
            dict(where="treffen", text="Was kann der weiße Springer schlagen? Kreise ein. Was lohnt sich am meisten?",
                 boards=["t4-aufgabe"], line=True, answer="Den Springer und den Turm. Am meisten lohnt der Turm: 5 "
                 "Punkte, und niemand schlägt zurück."),
            dict(where="zuhause", text="Mach einen Punkt auf alle Felder, die der Springer erreicht. Wo ist er "
                                       "stärker?",
                 boards=["t4-mitte", "t4-ecke"], labels=["Mitte", "Ecke"], half=True, line=True,
                 answer="In der Mitte acht Felder, in der Ecke nur zwei. In der Mitte ist er stärker."),
            dict(where="zuhause", text="Schleichweg: Der Springer will zum Stern. Er darf nicht schlagen und nur auf Felder springen, "
                                       "die Turm und Läufer nicht angreifen. Schwarz zieht nicht. Male den Weg ein.",
                 boards=["t4-weg"],
                 answer="Vier Sprünge: d7–f8–e6–c7–a6. Es ist der einzige sichere Weg mit so wenigen Sprüngen."),
            dict(where="zuhause", text="Wer bin ich?\n„Ich springe im L, ob Figur oder nicht,\nund wer mir im Weg "
                                       "steht, der stört mich nicht.“",
                 line=True, answer="Der Springer."),
        ],
    ),
    5: dict(
        title="Der Bauer und die Grundstellung",
        coach="Coach Vogel sagt: Geradeaus ziehen, schräg schlagen!",
        tasks=[
            dict(where="treffen", text="Was kann der weiße Bauer schlagen? Was der Springer? Kreise ein.",
                 boards=["t5-aufgabe"], answer="Der Bauer schlägt den Bauern schräg links vor ihm. Der Springer "
                 "schlägt den Läufer."),
            dict(where="zuhause", text="Welche weißen Bauern können etwas schlagen? Zieh Pfeile. Und welcher Bauer "
                                       "darf zwei Felder auf einmal ziehen?",
                 boards=["t5-bauern"], line=True, answer="Vier Bauern können schlagen: Der Bauer ganz links (a2) "
                 "schlägt den Bauern schräg vor ihm, der Bauer auf c4 den Springer oder den Bauern, der auf e4 den "
                 "Bauern, der auf h4 den Turm. Zwei Felder darf nur der Bauer ganz links ziehen. Der Bauer auf h2 "
                 "steht zwar auf dem Startfeld, aber zwei Felder vor ihm steht schon ein eigener Bauer."),
            dict(where="zuhause", text="Coach Vogels Suchbild: Beim Aufbauen sind drei Fehler passiert. Kreise sie "
                                       "ein.",
                 boards=["t5-suchbild"], answer="1. Bei Weiß sind König und Dame vertauscht. 2. Ein weißer Bauer "
                 "steht ein Feld zu weit vorn. 3. Bei Schwarz sind Springer und Läufer rechts vertauscht."),
            dict(where="zuhause", text="Wer bin ich?\n„Ich geh nur nach vorn und nie mehr zurück,\nich schlage schräg, "
                                       "und am Ende hab ich Glück.“",
                 line=True, answer="Der Bauer (am Ende wird er umgewandelt, meistens in eine Dame)."),
        ],
    ),
    6: dict(
        title="Rochade und Partie",
        coach="Lina sagt: Erst der König, dann der Turm!",
        tasks=[
            dict(where="treffen", text="Weiß ist am Zug. Darf Weiß kurz rochieren (rechts)? Darf Weiß lang rochieren "
                                       "(links)?",
                 boards=["t6-aufgabe"], line=True, answer="Lang ja, kurz nein: Der König müsste über ein Feld ziehen, "
                 "das der Läufer angreift."),
            dict(where="zuhause", text="Die Zeit ist um, keiner hat matt gesetzt. Zähle die Punkte: Bauer 1, Springer "
                                       "3, Läufer 3, Turm 5, Dame 9. Wer hat gewonnen?",
                 boards=["t6-zaehlen"], line=True, answer="Weiß hat 5 + 3 + 3 = 11 Punkte, Schwarz 3 + 2 = 5. Weiß "
                 "gewinnt."),
            dict(where="zuhause", text="Weiß ist am Zug. Darf Weiß rochieren?",
                 boards=["t6-schach", "t6-springer"], labels=["A", "B"], line=True,
                 answer="A: Nein, der König steht im Schach. Aus dem Schach heraus darf man nicht rochieren. B: Kurz "
                 "nein, der Springer steht im Weg. Lang ja."),
        ],
    ),
}

# --- Rätsel-Runden (Kopiervorlagen, 14.12.2026) ------------------------------------------------------------------
# Acht Rätsel je Treffen, ★ bis ★★★, die Kinder lösen zu zweit im eigenen Tempo. Was offen bleibt, geht mit nach
# Hause. Ab Treffen 3 kommen frühere Themen in neuer Form wieder. Jedes Rätsel: (Brett, Sterne, Rätselart, Frage an
# das Kind, Lösung für die Lehrkraft). Lösungsbild = Brett + "-l". Alle Lösungen prüft positions.check_raetsel().

RAETSEL_RUNDEN = {
    1: dict(
        title="Turm und Läufer",
        coach="Coach Vogel sagt: Erst schauen, dann ziehen!",
        items=[
            ("rr1-1", 1, "Geheimfigur",
             "Unter dem Fragezeichen steht ein weißer Turm oder ein weißer Läufer. Er kann den Springer schlagen, "
             "aber nicht den Bauern. Wer ist es?",
             "Der Läufer: Er fährt schräg zum Springer. Ein Turm könnte den Bauern schlagen, nicht den Springer."),
            ("rr1-2", 1, "Nie erreichbar",
             "Der Läufer sammelt Münzen. Welche Münzen bekommt er nie, egal wie oft er zieht? Streiche sie durch.",
             "Die drei Münzen auf hellen Feldern (e4, c6, g2). Der Läufer steht auf Dunkel und bleibt auf Dunkel."),
            ("rr1-3", 1, "Zwei auf einen Streich",
             "Mit welchem Zug greift der Turm zwei Figuren auf einmal an? Male den Zug als Pfeil ein.",
             "Td5: Der Turm greift Läufer und Springer an. Schwarz kann nur eine der beiden retten."),
            ("rr1-4", 2, "Zwei auf einen Streich",
             "Der Läufer will zwei Figuren auf einmal angreifen, und zwar auf einem Feld, auf dem ihn keiner "
             "schlagen kann. Wohin zieht er?",
             "Le4: Er greift beide Türme an. Ld7 greift auch zwei Figuren an, dort schlägt ihn aber der schwarze "
             "Läufer."),
            ("rr1-5", 2, "Schleichweg",
             "Der Turm will zum Stern. Er darf nicht schlagen und nur auf Felder ziehen, die kein Läufer angreift. Schwarz zieht nicht. "
             "Wie schafft er es in drei Zügen?",
             "Zwei Wege: f4–f1–a1–a2 oder f4–f6–a6–a2. Die kurzen Wege über f2 und a4 sind Fallen, dort schlägt ein "
             "Läufer. Mit Schlagen ginge auch f4–c4–c2–a2, das ist hier verboten."),
            ("rr1-6", 2, "Rettung",
             "Der schwarze Turm greift den weißen Läufer an. Auf welches Feld kann der Läufer flüchten, ohne "
             "geschlagen zu werden?",
             "Nur nach b4. Auf den sechs anderen Feldern (b6, c7, d8, c3, d2, e1) schlägt ihn ein Turm oder der "
             "Läufer."),
            ("rr1-7", 3, "Sammel-Duell",
             "Weiß ist am Zug. Welchen Stein holt Weiß so, dass Schwarz die Figur danach nicht schlagen kann? Steine "
             "halten auf wie Figuren.",
             "Le5. Holt der Läufer den Stein b4, schlägt ihn der Turm. Holt der Turm f6 oder c7, schlägt ihn der "
             "Läufer."),
            ("rr1-8", 3, "Knobelstern",
             "Stelle acht Türme auf das Brett, sodass keiner einen anderen angreift. Und wie viele Läufer schaffst "
             "du? Coach Vogel schafft 14.",
             "Türme: in jeder Reihe und jeder Linie genau einer, zum Beispiel auf der langen Schräge von a1 nach h8. "
             "Läufer: zum Beispiel acht auf der untersten Reihe und sechs auf der obersten, ohne die Ecken."),
        ],
    ),
    2: dict(
        title="Die Dame und die Figurenwerte",
        coach="Coach Vogel fragt: Wer schlägt zurück?",
        items=[
            ("rr2-1", 1, "Geheimfigur",
             "Unter dem Fragezeichen steht eine weiße Figur. Sie kann den Springer und den Turm schlagen. Welche "
             "Figur ist es?",
             "Die Dame: Den Turm erreicht sie gerade, den Springer schräg. Turm oder Läufer schaffen nur einen."),
            ("rr2-2", 1, "Punkte zählen",
             "Die Beutejagd ist aus. Jede Seite hatte am Anfang Turm, Läufer und Dame. Wie viele Punkte hat jede "
             "Seite geschlagen? Wer gewinnt?",
             "Weiß hat Dame und Läufer geschlagen: 9 + 3 = 12. Schwarz hat Dame und Turm geschlagen: 9 + 5 = 14. "
             "Schwarz gewinnt."),
            ("rr2-3", 2, "Zwei auf einen Streich",
             "Die Dame will zwei Figuren auf einmal angreifen, auf einem Feld, auf dem sie sicher ist. Wohin zieht "
             "sie?",
             "De4: Sie greift den Läufer f4 und den Turm an. Df1 greift auch beide an, dort schlägt aber der Turm."),
            ("rr2-4", 2, "Rettung mit Angriff",
             "Der Turm greift die Dame an. Rette sie so, dass sie sicher steht und dazu eine freie Beute angreift.",
             "Dh4: Dort ist sie sicher und greift den Läufer d4 an, den niemand beschützt. Dxe8 und Dxd7 sind "
             "Fallen, beide Figuren sind beschützt."),
            ("rr2-5", 2, "Schleichweg",
             "Die Dame will zum Stern. Sie darf nicht schlagen und nur auf Felder ziehen, die Schwarz nicht angreift. Schwarz zieht "
             "nicht. Wie schafft sie es in drei Zügen?",
             "Zwei Wege: h7–b7–b2–a1 oder h7–d7–d1–a1. Jeder Weg mit zwei Zügen landet auf einem Feld, das Schwarz "
             "angreift. Wer auf g1 schlägt, findet weitere Wege, das ist hier verboten."),
            ("rr2-6", 2, "Lohnt es sich?",
             "Weiß will den Turm schlagen, aber ihn beschützt der Läufer. Mit welcher Figur schlägst du zuerst? "
             "Rechne die Punkte aus.",
             "Zuerst der Läufer: Lxd5 Lxd5 Dxd5. Weiß bekommt 5 + 3 = 8 Punkte und gibt 3. Schlägt zuerst die Dame, "
             "geht sie verloren: 8 Punkte für 9."),
            ("rr2-7", 3, "Doppelangriff",
             "Die Dame kann auf mehreren Feldern zwei Figuren angreifen. Nur auf einem Feld steht sie sicher und "
             "greift zwei ungeschützte Figuren an. Wo?",
             "Df5: Sie greift den Turm d7 und den Läufer f3 an, beide ungeschützt. Auf b5 greift sie zwei beschützte "
             "Figuren an, auf d5, f6 und g4 wird sie geschlagen."),
            ("rr2-8", 3, "Knobelstern",
             "Eine Dame steht schon. Stelle sieben weitere dazu, sodass keine Dame eine andere angreift. Tipp: In "
             "jeder Reihe steht genau eine.",
             "Eine Lösung: a2, b5, c7, d1, e3, f8, g6, h4. Es gibt noch weitere."),
        ],
    ),
    3: dict(
        title="Schach, Matt und Patt",
        coach="Opa Theo fragt: Steht der König im Schach?",
        items=[
            ("rr3-1", 1, "Notausgang",
             "Schwarz ist am Zug und steht im Schach. Nur ein Zug rettet den König. Welcher?",
             "Txe4: Der Turm schlägt den Angreifer. Weglaufen geht nicht (a7 und b7 greift der Turm h7 an, b8 der "
             "weiße König), blockieren auch nicht."),
            ("rr3-2", 1, "Matt in 1",
             "Weiß ist am Zug und setzt in einem Zug matt. Male den Zug als Pfeil ein.",
             "Tc8#: Der Turm h7 sperrt die Reihe vor dem König, der Turm c8 gibt Schach."),
            ("rr3-3", 1, "Königsweg",
             "Weiß ist am Zug. Auf welche Felder darf der weiße König ziehen? Mach einen Punkt.",
             "Auf e6, f6 und f4. Die Felder links greift der Turm an, e4 und f5 der Läufer."),
            ("rr3-4", 2, "Schach-Sammler",
             "Weiß ist am Zug. Wie viele verschiedene Züge geben Schach? Finde alle!",
             "Fünf: Lc5+, Dc5+, Da5+, Td7+ und Ta4+. Lc5 und Dc5 sind zwei verschiedene Züge. Dg7 und De3 sind "
             "kein Schach, dort stehen eigene Figuren dazwischen. Bei keinem Schach kann Schwarz etwas schlagen."),
            ("rr3-5", 2, "Patt-Falle",
             "Die weiße Dame zieht auf eines der beiden Punktfelder. Welcher Zug setzt matt, welcher macht Patt?",
             "Dg7 ist Matt, der weiße König beschützt die Dame. Df6 ist Patt: kein Schach, aber der schwarze König "
             "hat kein freies Feld."),
            ("rr3-6", 2, "Matt-Sammler",
             "Weiß ist am Zug. Drei Züge setzen sofort matt. Findest du alle drei?",
             "Dg8#, Dh5# und Dh1#. Auf g8 beschützt der Turm die Dame."),
            ("rr3-7", 3, "Schach mit Folgen",
             "Weiß ist am Zug. Finde ein Schach, das zugleich den schwarzen Turm angreift.",
             "De3+: Schach und Angriff auf den Turm. Der König muss weg, dann schlägt die Dame den Turm."),
            ("rr3-8", 3, "Knobelstern",
             "Wie viele Könige passen auf das Brett, ohne dass zwei nebeneinander stehen, auch nicht schräg? Coach "
             "Vogel schafft 16.",
             "16: auf jedem zweiten Feld jeder zweiten Reihe, zum Beispiel auf den Linien a, c, e und g in den "
             "Reihen 1, 3, 5 und 7."),
        ],
    ),
    4: dict(
        title="Der Springer",
        coach="Coach Vogel sagt: Zwei gerade, eins zur Seite!",
        items=[
            ("rr4-1", 1, "Geheimfigur",
             "Unter dem Fragezeichen steht eine weiße Figur. Sie greift Turm und Dame an, aber nicht den Läufer. "
             "Welche Figur ist es?",
             "Der Springer. Eine Dame oder ein Turm würde von dort den Läufer angreifen, ein Läufer keinen der drei."),
            ("rr4-2", 1, "Gabel",
             "Weiß ist am Zug. Welcher Springersprung gibt Schach und greift zugleich die Dame an?",
             "Sc6+: Der König muss weg, dann schlägt der Springer die Dame. Sb5+ ist auch Schach, greift die Dame "
             "aber nicht an."),
            ("rr4-3", 2, "Rettung",
             "Der schwarze Turm greift den Springer an. Wohin springt er, ohne geschlagen zu werden?",
             "Nur nach e3. Die sieben anderen Felder greifen die Türme oder der Läufer an."),
            ("rr4-4", 2, "Käfig",
             "Mit welchem Turmzug nimmst du dem schwarzen Springer alle seine Felder weg?",
             "Tc7: Jetzt greift Weiß alle vier Felder an, auf die der Springer springen kann. b7, c6 und f7 der "
             "Turm, e6 der Läufer."),
            ("rr4-5", 2, "Farbwechsel",
             "Lina sagt: „Mein Springer kommt in genau drei Sprüngen zu jedem der beiden Sterne.“ Stimmt das?",
             "Nein, nur zum Stern auf dem dunklen Feld, zum Beispiel b1–d2–f3–g5. Der Springer wechselt bei jedem "
             "Sprung die Farbe: Nach drei Sprüngen steht er immer auf Dunkel."),
            ("rr4-6", 2, "Notausgang",
             "Der weiße König steht im Schach. Nur ein Zug rettet ihn. Welcher?",
             "Sxa5: Der Springer schlägt den Angreifer. Weglaufen geht nicht, und der König darf den Turm nicht "
             "schlagen, denn die Dame beschützt ihn."),
            ("rr4-7", 3, "Eingesperrt",
             "Weiß setzt in einem Zug matt. Vorsicht: Zwei andere Schachgebote sind kein Matt!",
             "Sf7#: Der schwarze König ist von seinen eigenen Figuren eingesperrt. Lxg7+ und Sg6+ sind nur Schach: "
             "Nach Lxg7+ schlägt der König oder der Turm, nach Sg6+ der Läufer h7."),
            ("rr4-8", 3, "Knobelstern",
             "Wie viele Springer passen auf das Brett, ohne dass einer einen anderen angreift? Tipp: Denk an die "
             "Farben.",
             "32: alle auf die hellen Felder (oder alle auf die dunklen). Ein Springer landet immer auf der anderen "
             "Farbe, also greift keiner einen anderen an."),
        ],
    ),
    5: dict(
        title="Der Bauer",
        coach="Coach Vogel sagt: Geradeaus ziehen, schräg schlagen!",
        items=[
            ("rr5-1", 1, "Bauerngabel",
             "Mit welchem Bauernzug greift Weiß zwei Figuren auf einmal an?",
             "d5: Der Bauer greift Springer und Turm an, und niemand kann ihn schlagen."),
            ("rr5-2", 1, "Umwandlung",
             "Der Bauer wird umgewandelt. In welche zwei Figuren kann er sich verwandeln, damit es sofort Matt ist?",
             "In eine Dame oder einen Turm (d8=D# oder d8=T#). Die Felder vor dem schwarzen König beschützt der "
             "weiße König."),
            ("rr5-3", 2, "Sicher schlagen",
             "Drei weiße Bauern können etwas schlagen. Welcher Schlag ist sicher und lohnt sich am meisten?",
             "gxh4: Der Bauer schlägt den Springer, und niemand schlägt zurück. Schlägt ein Bauer auf c4, nimmt ihn "
             "der Läufer."),
            ("rr5-4", 2, "Bauer setzt matt",
             "Weiß ist am Zug. Ein Bauer setzt matt. Welcher, und wohin zieht er?",
             "d6#: Der Bauer gibt Schach. Alle Felder des Königs sind angegriffen, und den Bauern beschützt der "
             "weiße König."),
            ("rr5-5", 2, "Wettlauf",
             "Weiß ist am Zug, nur der Bauer läuft. Holt ihn der schwarze König ein, bevor er eine Dame wird?",
             "Nein: c5, c6, c7, c8, der König ist einen Schritt zu spät. Trick: ein Quadrat vom Bauern bis zur "
             "letzten Reihe malen (c4 bis g8). Steht der König darin, holt er den Bauern."),
            ("rr5-6", 2, "Bauern-Krieg",
             "Bauern-Krieg, Weiß ist am Zug. Mit einem Zug gewinnt Weiß sofort, obwohl kein Bauer ankommt. Welcher?",
             "dxe3: Danach kann Schwarz keinen Bauern mehr ziehen. Wer nicht ziehen kann, verliert."),
            ("rr5-7", 3, "Überraschung",
             "Weiß setzt mit dem Bauern in einem Zug matt. Überlege gut, was aus ihm wird!",
             "f8=S#: Der Bauer wird ein Springer und gibt Schach, der König ist von eigenen Figuren eingesperrt. "
             "Eine Dame auf f8 gäbe nicht einmal Schach."),
            ("rr5-8", 3, "Knobelstern",
             "Bauern-Krieg, Weiß ist am Zug. Mit einem Zug kommt Weiß sicher durch, egal was Schwarz tut. Welcher?",
             "b6! Nach axb6 folgt c6, und nach bxc6 läuft der a-Bauer durch. Nach cxb6 folgt a6, und nach bxa6 "
             "läuft der c-Bauer durch."),
        ],
    ),
    6: dict(
        title="Rochade und ganze Partie",
        coach="Opa Theo sagt: Vor jedem Zug drei Fragen: Schach? Schlagen? Was droht?",
        items=[
            ("rr6-1", 1, "Rochade",
             "Weiß ist am Zug. Darf Weiß kurz rochieren? Und lang?",
             "Lang ja. Kurz nein: Der König würde auf g1 landen, und dieses Feld greift der Läufer an."),
            ("rr6-2", 2, "Rochade",
             "Der schwarze Turm greift das Feld neben dem linken weißen Turm an. Darf Weiß trotzdem lang rochieren?",
             "Ja, beide Rochaden gehen. Über b1 springt nur der Turm. Der König zieht über d1 nach c1, und diese "
             "Felder greift niemand an."),
            ("rr6-3", 1, "Drei Fragen",
             "Schwarz hat gerade den Läufer gezogen. Weiß ist am Zug. Stell dir die drei Fragen. Was spielst du?",
             "hxg4: Der Bauer schlägt den Läufer, und niemand schlägt zurück. Lxf7+ ist zwar Schach, aber der König "
             "schlägt den Läufer."),
            ("rr6-4", 2, "Drei Fragen",
             "Weiß ist am Zug. Die Dame könnte die schwarze Dame schlagen. Gibt es etwas noch Besseres?",
             "Te8#: Der Turm setzt matt, die eigenen Bauern sperren den König ein. Erst nach Schach fragen, dann "
             "nach Schlagen!"),
            ("rr6-5", 2, "Drei Fragen",
             "Weiß ist am Zug. Was droht Schwarz? Wie verteidigst du dich?",
             "Schwarz droht Dxf2 matt, der Läufer c5 hilft dabei. Gut sind De2 oder Df3 (sie beschützen f2), g3 "
             "(greift zugleich die Dame an) oder d4 (sperrt den Läufer und greift ihn an). Auch Sh3 beschützt f2, "
             "steht am Rand aber schlechter. Ein anderer Zug? Am Brett prüfen, ob Dxf2 dann noch matt ist."),
            ("rr6-6", 2, "Drei Fragen",
             "Weiß ist am Zug. Zwei Springerzüge geben Schach. Welcher gewinnt etwas?",
             "Sc7+: Schach und Angriff auf den Turm a8 (Gabel). Der König muss weg, dann schlägt der Springer den "
             "Turm. Bei Sd6+ schlägt die schwarze Dame den Springer."),
            ("rr6-7", 3, "Matt mit Rochade",
             "Weiß setzt in einem Zug matt, mit einem ganz besonderen Zug. Mit welchem?",
             "Kurze Rochade (das Lösungsbild zeigt die Stellung danach): Der Turm landet auf f1 und gibt Schach. "
             "Alle Felder rund um den König sind angegriffen."),
            ("rr6-8", 3, "Knobelstern",
             "Die kürzeste Partie: Schwarz setzt schon im zweiten Zug matt, weil Weiß zweimal schlecht zieht. Wie "
             "geht das?",
             "1. f3 e5 2. g4 Dh4#. Die weißen Bauern haben den Weg zum König frei gemacht. Es klappt auch mit f4 "
             "statt f3 oder e6 statt e5."),
        ],
    ),
}

PASS_STATIONS = [
    (1, "rook", "Brett, Turm, Läufer", ["Ich weiß, wann man gewonnen hat.", "Ich lege das Brett richtig hin.", "Turm und Läufer ziehen bei mir richtig."]),
    (2, "queen", "Dame", ["Ich kenne die Werte der Figuren.", "Ich schaue vor dem Schlagen, wer zurückschlägt."]),
    (3, "king", "König", ["Ich erkenne ein Schach.", "Ich kenne Opa Theos drei Notausgänge."]),
    (4, "knight", "Springer", ["Mein Springer hüpft im L.", "Ich finde seine acht Felder in der Mitte."]),
    (5, "pawn", "Bauer", ["Mein Bauer schlägt schräg.", "Ich baue alle Figuren allein auf."]),
    (6, "king", "Ganze Partie", ["Ich kenne die Rochade.", "Ich spiele eine ganze Partie."]),
]

SITUATIONS = [
    ("Die Kinder lesen noch nicht sicher (Klasse 1).",
     "Lesen Sie die Spielkarte und die Aufgaben auf dem Rätselblatt laut vor, eine Regel nach der anderen. Kinder, "
     "die schon lesen, lesen ihrem Partner vor. In der App spricht Coach Vogel die Erklärungen."),
    ("Ein Kind hat ein Treffen verpasst.",
     "Geben Sie ihm das Rätselblatt mit. Zu Hause holt es die Lektion in der App oder das Rätselblatt nach. Beim "
     "nächsten Treffen zeigt ihm ein Helferkind beim Ankommen am Brett, was neu war. Den Stempel im Schach-Pass "
     "gibt es, sobald es nachgeholt ist."),
    ("Einige Kinder spielen schon gut.",
     "Machen Sie sie zu Helfern: Sie prüfen den Aufbau, erklären einem anderen Kind ein Minispiel oder spielen gegen "
     "die Leitung. Sie bekommen die „Für Schnelle“-Aufgaben und die Knobelsterne der Rätsel-Runden."),
    ("Die Zahl der Kinder ist ungerade.",
     "Ein Dreierteam: Zwei spielen, das dritte Kind ist Schiedsrichter und zählt. Nach jeder Runde wird getauscht."),
    ("Zwei Kinder streiten über einen Zug.",
     "Hand heben lassen. Stellung gemeinsam ansehen und mit dem Finger nachfahren. Ein unmöglicher Zug wird "
     "zurückgenommen, ohne Strafe."),
    ("Ein Kind verliert immer.",
     "Partner wechseln. In den Minispielen spielt es zuerst die stärkere Seite (zum Beispiel Weiß in der "
     "Königsjagd). Loben Sie gute Züge, nicht nur Siege."),
    ("Patt bringt alle durcheinander.",
     "Immer dieselbe erste Frage stellen: „Steht der König im Schach?“ Ja und kein Ausweg: Matt. Nein und kein Zug: "
     "Patt."),
    ("Die Kinder wollen nur noch ganze Partien spielen.",
     "Gut so! Die Minispiele bleiben trotzdem: Sie üben genau das, was in der Partie gebraucht wird. Ab Treffen 6 gibt "
     "es die ganze Partie."),
    ("Die Gruppe ist groß (mehr als 14 Kinder).",
     "Eine zweite Person einplanen, zum Beispiel ein älteres Kind, das schon Schach spielt, oder eine Elternhilfe."),
    ("Das Gerät oder der Beamer streikt.",
     "Kein Problem: Zeigen Sie das Neue am Brett. Alles, was die App zeigt, steht auch in diesem Leitfaden."),
]

IDEAS = [
    dict(title="Was hängt?", board="idee-haengt",
         short="Vor jedem Zug fragen: Steht bei mir oder beim Gegner eine Figur ungeschützt?",
         text="Vor jedem Zug fragen: Steht eine Figur ungeschützt? Hier: Weiß ist am Zug. Welcher schwarze Bauer "
              "hängt?",
         answer="Der Bauer in der Mitte (e5). Ihn beschützt niemand, der weiße Springer schlägt ihn.",
         app="2. Klasse: „Der Schach-Taschengeld-Check“, Arena: Figuren-Check"),
    dict(title="Die vier Retter", board="idee-retter",
         short="Eine angegriffene Figur retten: weglaufen, blockieren, schlagen oder decken.",
         text="Eine angegriffene Figur hat vier Retter: weglaufen, blockieren, schlagen oder decken. Hier greift "
              "der schwarze Turm den weißen Springer an. Weiß ist am Zug. Was ist am besten?",
         answer="Den Angreifer schlagen: Der Läufer schlägt den Turm (Lxe8).",
         app="2. Klasse: „Die vier Retter“, Arena: Rette dich!, Wachposten"),
    dict(title="Gut beginnen", board="idee-drohung",
         short="Vier Regeln für den Anfang einer Partie, und wie man ein schnelles Matt abwehrt.",
         text="Vier Regeln für den Anfang: Mitte besetzen, Springer heraus, Läufer heraus, rochieren. Und "
              "aufpassen! Schwarz ist am Zug, Weiß droht ein schnelles Matt. Womit? Wie hilft sich Schwarz?",
         answer="Die Dame schlägt den Bauern neben dem schwarzen König (Dxf7#). Schwarz verhindert das zum Beispiel "
                "mit g6 oder De7.",
         app="2. Klasse: „Die 4 Eröffnungs-Regeln“"),
    dict(title="Treppenmatt", board="idee-treppe",
         short="Zwei Türme setzen abwechselnd Schach, wie die Stufen einer Treppe, bis zum Matt.",
         text="Zwei Türme setzen abwechselnd Schach, wie Stufen einer Treppe. Hier: Weiß ist am Zug und setzt in "
              "einem Zug matt.",
         answer="Der untere Turm zieht ganz nach oben (Tb8#).",
         app="Arena: Treppenmatt-Rennen"),
    dict(title="Die Springer-Gabel", board="idee-gabel",
         short="Ein Springer greift zwei Figuren auf einmal an.",
         text="Ein Springer greift zwei Figuren auf einmal an. Hier: Weiß ist am Zug. Welcher Sprung gewinnt die "
              "Dame?",
         answer="Der Springer springt nach e7: Schach und Angriff auf die Dame zugleich (Se7+).",
         app="2. Klasse: „Die Springer-Gabel“, Arena: Gabel-Detektiv"),
    dict(title="Klassenturnier", board=None,
         short="Zwei Partien je Treffen gegen verschiedene Gegner, Punkte für alle.",
         text="Jedes Kind spielt zwei Partien gegen verschiedene Gegner, 15 Minuten je Partie. Sieg 2 Punkte, "
              "Unentschieden 1. Wer mag, spielt im nächsten Treffen zwei weitere Runden. Gelobt werden alle, nicht "
              "nur die Besten.",
         answer=None,
         app="Freies Spiel gegen Leo, Lina oder Opa Theo"),
]

# Seite und Leitfaden (26.12.2026): Der Deutsche Bildungsserver verlangt, dass KI-Inhalte kenntlich gemacht sind.
TRANSPARENZ = ("Texte, Rätsel und Zeichnungen dieses Kurses sind mit Unterstützung von KI-Werkzeugen entstanden. Alle "
               "Stellungen und Lösungen wurden mit Schachprogrammen nachgerechnet, die Inhalte wurden geprüft.")

SCHOOL_FACTS = [
    ("Kauf", "Schulen können die App über den Apple School Manager kaufen, eine Lizenz je Gerät. Ab 20 Lizenzen "
             "gibt es 50 % Bildungsrabatt. Es gibt kein Abo und keine In-App-Käufe."),
    ("Geräte", "iPhone ab iOS 17, iPad ab iPadOS 17, Mac ab macOS 14. Für Android gibt es die App nicht, der Kurs "
               "geht aber ganz auf Papier."),
    ("Spielstand", "Er liegt auf dem Gerät, ohne Profile und ohne Abgleich. Für „Geteiltes iPad“ mit wechselnder "
                   "Anmeldung ist die App nicht geeignet, dort kann der Fortschritt verloren gehen. Am besten "
                   "funktioniert ein Gerät für die ganze Gruppe."),
    ("Daten", "Die Kinder brauchen kein Konto. Es gibt keine Werbung und kein Tracking."),
    ("Internet", "Lektionen, Rätsel, Mini-Games und Partien gegen den Computer brauchen keins. Online gehen nur Partien mit "
                 "Freunden über Game Center und der Link zum Bewerten."),
]

# Infoblatt „ChessLeo auf dem Schul-iPad“ (27.12.2026): Angaben für den App-Antrag beim Schulträger. Die Fragen kommen aus
# echten Formularen (Bremen, Bayern, Hamm). Nur Tatsachen aus App und App Store, keine rechtliche Bewertung.
SCHULANTRAG_STAND = "Version 1.0.11, Dezember 2026"
SCHULANTRAG_APP = [
    ("Name im App Store", "ChessLeo: Schach für Kinder"),
    ("Anbieter", "Tobias Schudy (ChessLeo Academy)"),
    ("Link", "apps.apple.com/de/app/id6814943166"),
    ("Gerät, Größe, Sprachen", "iPad ab iPadOS 17, rund 263 MB, Deutsch und sechs weitere Sprachen"),
    ("Alter", "Kategorie „Kinder“, Freigabe 4+. Gemacht für Grundschulkinder von etwa 6 bis 10 Jahren"),
    ("Preis", "4,99 € einmalig, eine Lizenz je Gerät. Ab 20 Lizenzen 50 % Bildungsrabatt (Apple School Manager)"),
]
SCHULANTRAG_FRAGEN = [
    ("Registrierung oder Konto nötig?", "Nein", "Auch eine E-Mail-Adresse wird nicht abgefragt."),
    ("Werbung oder Tracking?", "Nein", "Auch keine Werbe-Kennung und keine Analyse-Dienste."),
    ("In-App-Käufe, Abo, Zusatzlizenz?", "Nein", "Mit dem Kauf ist alles enthalten."),
    ("Daten an den Anbieter?", "Nein", "Die App schickt ihm keine. Im App Store steht „Keine Daten erfasst“."),
    ("Was speichert das iPad?", "Spielstand", "Dazu Einstellungen und, nur wenn jemand ihn einträgt, einen Namen für "
                                              "Urkunde oder Spielerprofil. Ein Spitzname genügt."),
    ("Internet nötig?", "Nein", "Lektionen, Rätsel, Mini-Games und Partien gegen den Computer laufen ohne."),
    ("Spielen mit anderen Kindern?", "Freiwillig", "Im selben Raum oder mit Freunden über Apple Game Center, ohne "
                                                   "Chat. Mehrspieler-Spiele in Game Center kann die Geräteverwaltung "
                                                   "sperren."),
    ("Zugriff auf das lokale Netzwerk?", "Ja, ablehnbar", "Für Partien im selben Raum meldet sich die App mit Spitzname, "
                                                          "Avatar und einer Zufallskennung bei Geräten in der Nähe. "
                                                          "Ohne Erlaubnis läuft alles andere weiter."),
    ("Kamera, Mikrofon, Standort?", "Nein", "Die App fragt nicht danach."),
    ("„Geteiltes iPad“?", "Nicht geeignet", "Der Spielstand liegt auf dem Gerät, ohne Profile und ohne Abgleich."),
]
SCHULANTRAG_TEXTE = [
    ("Kurzbeschreibung",
     "ChessLeo Academy ist eine Schachschule für Grundschulkinder. Coach Vogel erklärt in über 40 Lektionen Schritt für "
     "Schritt die Figuren und Regeln, erste Mattbilder und Endspiele und liest jede Lektion vor. Dazu gibt es Rätsel, "
     "Mini-Games und Partien gegen verschieden starke Computergegner. Einmalkauf ohne Werbung, Abo und Konto."),
    ("Einsatz in der Schach-AG (eine Lizenz genügt)",
     "Schach-AG oder Ganztag, Jahrgangsstufen 1 bis 4. Ein iPad am Beamer zeigt höchstens 7 Minuten je Treffen die neue "
     "Figur. Danach lösen die Kinder Rätsel auf Papier und spielen am Brett. Grundlage ist der kostenlose Grundkurs in "
     "6 Treffen von chessleo.de."),
    ("Einsatz mit einem iPad je Kind (eine Lizenz je Gerät)",
     "Freiarbeit oder Ganztag, Jahrgangsstufen 1 bis 4. Jedes Kind geht die Lektionen im eigenen Tempo durch und nimmt "
     "immer dasselbe iPad, weil der Spielstand auf dem Gerät bleibt."),
]
