"""Texts of the printables in every language (tools/build_ratgeber.py).

Poster „So ziehen die Schachfiguren“ in all seven app languages; the puzzle booklet in German and English.
Piece names, notation letters and chess terms are the app's own (ChessLeo/Localizable.xcstrings,
ChessNotation.swift): English and Chinese write moves with K Q R B N, like the app.
Values may contain <b>; everything else is plain text. French puts a no-break space before : and inside « ».
"""

SITE = "https://chessleo.de"
NB = " "  # no-break space (French punctuation)

# Order of the six poster panels: piece, square of the example board, value (None = the king's word)
POSTER_ORDER = [("king", "e4", None), ("queen", "d4", "9"), ("rook", "d4", "5"), ("bishop", "c4", "3"),
                ("knight", "d4", "3"), ("pawn", None, "1")]

POSTER = {
    "de": dict(
        html_lang="de", pdf="chessleo-schachfiguren-poster-{size}.pdf", qr=f"{SITE}/ratgeber/schachfiguren-poster.html",
        doc_title="So ziehen die Schachfiguren – ChessLeo",
        brand="ChessLeo Academy · Poster zum Aufhängen",
        title="So ziehen die Schachfiguren",
        legend_move="hierhin kann die Figur ziehen",
        legend_capture="hier kann sie schlagen",
        legend_note="Alle Figuren schlagen so, wie sie ziehen – nur der Bauer nicht.",
        letter="Buchstabe: ", none="keiner", value="Wert: ", king_value="unersetzlich",
        names=["König", "Dame", "Turm", "Läufer", "Springer", "Bauer"],
        letters=["K", "D", "T", "L", "S", None],
        rules=[
            "Zieht ein Feld in jede Richtung. Er darf nie auf ein Feld, das angegriffen ist.",
            "Zieht so weit sie will: gerade und schräg.",
            "Zieht so weit er will: gerade nach vorn, nach hinten und zur Seite.",
            "Zieht so weit er will, aber nur schräg. Er bleibt immer auf seiner Feldfarbe.",
            "Springt im „L“: zwei Felder gerade und eins zur Seite oder eins gerade und zwei zur Seite. Er darf über "
            "andere Figuren springen.",
            "Zieht ein Feld vorwärts, beim ersten Zug auch zwei. Er schlägt schräg nach vorn. Steht eine Figur direkt "
            "vor ihm, ist er blockiert.",
        ],
        setup="Die Aufstellung", setup_alt="Grundstellung",
        start="Aufstellen und los",
        start_text="Rechts unten liegt ein helles Feld. Die Dame steht auf ihrer Farbe: die weiße auf d1 (hell), die "
                   "schwarze auf d8 (dunkel). Weiß beginnt, dann wird abwechselnd gezogen.",
        check_head="Schach, Matt und Patt",
        check="<b>Schach:</b> Der König wird angegriffen. Er muss sofort gerettet werden: wegziehen, dazwischenziehen "
              "oder den Angreifer schlagen.",
        mate="<b>Matt:</b> Der König steht im Schach und kann nicht gerettet werden. Wer mattsetzt, gewinnt die Partie.",
        stalemate="<b>Patt:</b> Wer am Zug ist, steht nicht im Schach, hat aber keinen erlaubten Zug. Die Partie endet "
                  "unentschieden.",
        special_head="Drei Sonderregeln",
        castling="<b>Rochade:</b> König und Turm ziehen in einem Zug: Der König geht zwei Felder zum Turm, der Turm "
                 "springt über ihn auf das Feld daneben. Nur erlaubt, wenn beide noch nicht gezogen haben und alles "
                 "dazwischen frei ist. Der König darf dabei nicht im Schach stehen, über kein angegriffenes Feld ziehen "
                 "und auf keinem landen.",
        promotion="<b>Umwandlung:</b> Erreicht ein Bauer die letzte Reihe, wird er sofort zu Dame, Turm, Läufer oder "
                  "Springer – meistens zur Dame.",
        en_passant="<b>En passant:</b> Zieht ein Bauer zwei Felder vor und landet direkt neben einem gegnerischen "
                   "Bauern, darf dieser ihn im nächsten Zug schräg schlagen, als wäre er nur ein Feld gezogen.",
        label="Poster",
    ),
    "en": dict(
        html_lang="en", pdf="chessleo-chess-pieces-poster-en-{size}.pdf",
        qr=f"{SITE}/en/guide/chess-pieces-poster.html",
        doc_title="How the Chess Pieces Move – ChessLeo",
        brand="ChessLeo Academy · Poster for your wall",
        title="How the Chess Pieces Move",
        legend_move="the piece can move here",
        legend_capture="it can capture here",
        legend_note="Every piece captures the way it moves – except the pawn.",
        letter="Letter: ", none="none", value="Value: ", king_value="priceless",
        names=["King", "Queen", "Rook", "Bishop", "Knight", "Pawn"],
        letters=["K", "Q", "R", "B", "N", None],
        rules=[
            "Moves one square in any direction. It may never move to a square that is attacked.",
            "Moves as far as she likes: straight and diagonally.",
            "Moves as far as it likes: straight forward, backward and sideways.",
            "Moves as far as it likes, but only diagonally. It always stays on squares of its own color.",
            "Jumps in an “L”: two squares straight and one to the side, or one straight and two to the side. It may "
            "jump over other pieces.",
            "Moves one square forward, two on its first move if it likes. It captures diagonally forward. If a piece "
            "stands right in front of it, it is blocked.",
        ],
        setup="The setup", setup_alt="Starting position",
        start="Set up and go",
        start_text="The square in the bottom right corner is a light one. The queen goes on her own color: the white "
                   "queen on d1 (light), the black queen on d8 (dark). White moves first, then the players take turns.",
        check_head="Check, checkmate and stalemate",
        check="<b>Check:</b> The king is attacked. It must be saved at once: move away, block, or capture the attacker.",
        mate="<b>Checkmate:</b> The king is in check and cannot be saved. Whoever gives checkmate wins the game.",
        stalemate="<b>Stalemate:</b> The player to move is not in check but has no legal move. The game is a draw.",
        special_head="Three special rules",
        castling="<b>Castling:</b> King and rook move in one turn: the king goes two squares toward the rook, and the "
                 "rook jumps over it to the square next to it. Only allowed if neither has moved yet and every square "
                 "between them is empty. The king may not be in check, cross an attacked square or land on one.",
        promotion="<b>Promotion:</b> When a pawn reaches the last rank, it becomes a queen, rook, bishop or knight "
                  "right away – usually a queen.",
        en_passant="<b>En passant:</b> If a pawn moves two squares forward and lands right next to an enemy pawn, that "
                   "pawn may capture it diagonally on the very next move, as if it had moved only one square.",
        label="Poster",
    ),
    "es": dict(
        html_lang="es", pdf="chessleo-chess-pieces-poster-es-{size}.pdf", qr=f"{SITE}/es/",
        doc_title="Cómo se mueven las piezas de ajedrez – ChessLeo",
        brand="ChessLeo Academy · Póster para colgar",
        title="Cómo se mueven las piezas de ajedrez",
        legend_move="aquí puede moverse la pieza",
        legend_capture="aquí puede capturar",
        legend_note="Todas las piezas capturan como se mueven, excepto el peón.",
        letter="Letra: ", none="ninguna", value="Valor: ", king_value="insustituible",
        names=["Rey", "Dama", "Torre", "Alfil", "Caballo", "Peón"],
        letters=["R", "D", "T", "A", "C", None],
        rules=[
            "Se mueve una casilla en cualquier dirección. Nunca puede ir a una casilla atacada.",
            "Se mueve tan lejos como quiera: en línea recta y en diagonal.",
            "Se mueve tan lejos como quiera: en línea recta hacia delante, hacia atrás y hacia los lados.",
            "Se mueve tan lejos como quiera, pero solo en diagonal. Siempre se queda en las casillas de su color.",
            "Salta en «L»: dos casillas rectas y una al lado, o una recta y dos al lado. Puede saltar por encima de "
            "otras piezas.",
            "Avanza una casilla; en su primer movimiento, también dos. Captura en diagonal hacia delante. Si hay una "
            "pieza justo delante, queda bloqueado.",
        ],
        setup="La posición inicial", setup_alt="Posición inicial",
        start="Colocar y a jugar",
        start_text="La casilla de abajo a la derecha es clara. La dama va en su color: la blanca en d1 (clara), la "
                   "negra en d8 (oscura). Empiezan las blancas y después se juega por turnos.",
        check_head="Jaque, jaque mate y ahogado",
        check="<b>Jaque:</b> El rey está atacado. Hay que salvarlo enseguida: moverlo, poner una pieza en medio o "
              "capturar a la pieza que ataca.",
        mate="<b>Jaque mate:</b> El rey está en jaque y no se puede salvar. Quien da jaque mate gana la partida.",
        stalemate="<b>Ahogado:</b> El jugador al que le toca mover no está en jaque, pero no tiene ningún "
                  "movimiento permitido. La partida termina en tablas.",
        special_head="Tres reglas especiales",
        castling="<b>Enroque:</b> Rey y torre se mueven en una sola jugada: el rey avanza dos casillas hacia la torre "
                 "y la torre salta sobre él a la casilla de al lado. Solo vale si ninguno de los dos se ha movido y no "
                 "hay nada entre ellos. El rey no puede estar en jaque, ni pasar por una casilla atacada, ni terminar "
                 "en una.",
        promotion="<b>Coronación:</b> Cuando un peón llega a la última fila, se convierte enseguida en dama, torre, "
                  "alfil o caballo; casi siempre en dama.",
        en_passant="<b>Captura al paso:</b> Si un peón avanza dos casillas y queda justo al lado de un peón contrario, "
                   "este puede capturarlo en diagonal en la jugada siguiente, como si solo hubiera avanzado una.",
        label="Póster",
    ),
    "fr": dict(
        html_lang="fr", pdf="chessleo-chess-pieces-poster-fr-{size}.pdf", qr=f"{SITE}/fr/",
        doc_title="Comment se déplacent les pièces d’échecs – ChessLeo",
        brand="ChessLeo Academy · Poster à afficher",
        title="Comment se déplacent les pièces d’échecs",
        legend_move="la pièce peut aller ici",
        legend_capture="ici, elle peut prendre",
        legend_note="Toutes les pièces prennent comme elles se déplacent – sauf le pion.",
        letter=f"Lettre{NB}: ", none="aucune", value=f"Valeur{NB}: ", king_value="irremplaçable",
        names=["Roi", "Dame", "Tour", "Fou", "Cavalier", "Pion"],
        letters=["R", "D", "T", "F", "C", None],
        rules=[
            "Se déplace d’une case dans toutes les directions. Il ne doit jamais aller sur une case attaquée.",
            f"Va aussi loin qu’elle veut{NB}: en ligne droite et en diagonale.",
            f"Va aussi loin qu’elle veut{NB}: tout droit vers l’avant, vers l’arrière et sur les côtés.",
            "Va aussi loin qu’il veut, mais seulement en diagonale. Il reste toujours sur les cases de sa couleur.",
            f"Saute en «{NB}L{NB}»{NB}: deux cases tout droit et une sur le côté, ou une case tout droit et deux sur "
            "le côté. Il peut sauter par-dessus les autres pièces.",
            "Avance d’une case, ou de deux à son premier coup. Il prend en diagonale vers l’avant. Si une pièce est "
            "juste devant lui, il est bloqué.",
        ],
        setup="La position de départ", setup_alt="Position de départ",
        start="On installe et on joue",
        start_text=f"La case en bas à droite est claire. La dame se place sur sa couleur{NB}: la blanche en d1 "
                   "(claire), la noire en d8 (foncée). Les Blancs commencent, puis on joue chacun son tour.",
        check_head="Échec, échec et mat, pat",
        check=f"<b>Échec{NB}:</b> Le roi est attaqué. Il faut le sauver tout de suite{NB}: le déplacer, s’interposer "
              "ou prendre l’attaquant.",
        mate=f"<b>Échec et mat{NB}:</b> Le roi est en échec et ne peut pas être sauvé. Celui qui fait échec et mat "
             "gagne la partie.",
        stalemate=f"<b>Pat{NB}:</b> Le joueur qui doit jouer n’est pas en échec, mais n’a aucun coup permis. La partie "
                  "est nulle.",
        special_head="Trois règles spéciales",
        castling=f"<b>Roque{NB}:</b> Le roi et la tour bougent en un seul coup{NB}: le roi va de deux cases vers la "
                 "tour, et la tour saute par-dessus lui sur la case voisine. Seulement si aucun des deux n’a encore "
                 "bougé et si rien ne se trouve entre eux. Le roi ne doit pas être en échec, ni traverser une case "
                 "attaquée, ni arriver sur une.",
        promotion=f"<b>Promotion{NB}:</b> Quand un pion atteint la dernière rangée, il devient tout de suite une dame, "
                  "une tour, un fou ou un cavalier – le plus souvent une dame.",
        en_passant=f"<b>Prise en passant{NB}:</b> Si un pion avance de deux cases et arrive juste à côté d’un pion "
                   "adverse, celui-ci peut le prendre en diagonale au coup suivant, comme s’il n’avait avancé que "
                   "d’une case.",
        label="Poster",
    ),
    "tr": dict(
        html_lang="tr", pdf="chessleo-chess-pieces-poster-tr-{size}.pdf", qr=f"{SITE}/tr/",
        doc_title="Satranç taşları nasıl hareket eder? – ChessLeo",
        brand="ChessLeo Academy · Duvar posteri",
        title="Satranç taşları nasıl hareket eder?",
        legend_move="taş buraya gidebilir",
        legend_capture="burada taş alabilir",
        legend_note="Bütün taşlar gittikleri gibi alır – piyon hariç.",
        letter="Harf: ", none="yok", value="Değer: ", king_value="vazgeçilmez",
        names=["Şah", "Vezir", "Kale", "Fil", "At", "Piyon"],
        letters=["Ş", "V", "K", "F", "A", None],
        rules=[
            "Her yöne bir kare gider. Saldırı altındaki bir kareye asla gidemez.",
            "İstediği kadar uzağa gider: düz ve çapraz.",
            "İstediği kadar uzağa gider: düz olarak ileri, geri ve yana.",
            "İstediği kadar uzağa gider, ama sadece çapraz. Her zaman kendi rengindeki karelerde kalır.",
            "“L” şeklinde atlar: iki kare düz ve bir kare yana ya da bir kare düz ve iki kare yana. Başka taşların "
            "üzerinden atlayabilir.",
            "Bir kare ileri gider, ilk hamlesinde iki kare de gidebilir. Çapraz ileri alır. Hemen önünde bir taş "
            "varsa ilerleyemez.",
        ],
        setup="Başlangıç dizilişi", setup_alt="Başlangıç konumu",
        start="Diz ve başla",
        start_text="Sağ alt köşedeki kare açık renklidir. Vezir kendi rengindeki kareye konur: beyaz vezir d1’e "
                   "(açık), siyah vezir d8’e (koyu). Beyaz başlar, sonra sırayla oynanır.",
        check_head="Şah, mat ve pat",
        check="<b>Şah:</b> Şaha saldırı var. Hemen kurtarılmalı: kaçmak, araya taş koymak ya da saldıran taşı almak.",
        mate="<b>Mat:</b> Şah, şah altında ve kurtarılamıyor. Mat eden oyunu kazanır.",
        stalemate="<b>Pat:</b> Sırası gelen oyuncu şah altında değil, ama kurallara uygun hiçbir hamlesi yok. Oyun "
                  "berabere biter.",
        special_head="Üç özel kural",
        castling="<b>Rok:</b> Şah ve kale tek hamlede oynar: Şah kaleye doğru iki kare gider, kale de onun üzerinden "
                 "atlayıp hemen yanındaki kareye geçer. Sadece ikisi de henüz oynamamışsa ve aralarındaki bütün kareler "
                 "boşsa yapılabilir. Şah o anda şah altında olmamalı, saldırı altındaki bir kareden geçmemeli ve "
                 "böyle bir karede durmamalı.",
        promotion="<b>Terfi:</b> Piyon son sıraya ulaşınca hemen vezir, kale, fil ya da ata dönüşür – çoğunlukla "
                  "vezire.",
        en_passant="<b>Geçerken alma:</b> Bir piyon iki kare ilerleyip rakip bir piyonun hemen yanına gelirse, rakip "
                   "piyon onu bir sonraki hamlede, sanki tek kare ilerlemiş gibi çapraz alabilir.",
        label="posteri",
    ),
    "zh": dict(
        html_lang="zh-CN", pdf="chessleo-chess-pieces-poster-zh-{size}.pdf", qr=f"{SITE}/zh/", cjk="SC",
        doc_title="国际象棋棋子怎么走 – ChessLeo",
        brand="ChessLeo Academy · 挂墙海报",
        title="国际象棋棋子怎么走",
        legend_move="棋子可以走到这里",
        legend_capture="可以在这里吃子",
        legend_note="所有棋子怎么走就怎么吃——只有兵例外。",
        letter="字母：", none="无", value="分值：", king_value="无可替代",
        names=["国王", "王后", "车", "象", "马", "兵"],
        letters=["K", "Q", "R", "B", "N", None],
        rules=[
            "向任意方向走一格。绝不能走到被攻击的格子上。",
            "想走多远就走多远：可以直走，也可以斜走。",
            "想走多远就走多远：向前、向后或向两侧直走。",
            "想走多远就走多远，但只能斜走。它永远停在同一种颜色的格子上。",
            "走“L”形：直走两格再横走一格，或直走一格再横走两格。它可以跳过其他棋子。",
            "向前走一格，第一步也可以走两格。它斜着向前吃子。正前方有棋子挡住时，它就不能前进。",
        ],
        setup="开局摆法", setup_alt="初始局面",
        start="摆好就开始",
        start_text="右下角是浅色格。王后站在和自己同色的格子上：白后在 d1（浅色），黑后在 d8（深色）。白方先走，然后双方轮流走棋。",
        check_head="将军、将死和逼和",
        check="<b>将军：</b>国王受到攻击，必须马上解救：移开国王、用棋子挡住，或吃掉进攻的棋子。",
        mate="<b>将死：</b>国王被将军，而且无法解救。将死对方的一方赢得这盘棋。",
        stalemate="<b>逼和：</b>轮到走棋的一方没有被将军，但没有任何合法的走法。这盘棋以和棋结束。",
        special_head="三条特殊规则",
        castling="<b>王车易位：</b>国王和车在同一步里移动：国王朝车的方向走两格，车越过国王，停在它旁边的格子上。"
                 "只有两者都还没走过、中间的格子都空着时才可以。国王此时不能被将军，不能经过被攻击的格子，也不能停在被攻击的格子上。",
        promotion="<b>升变：</b>兵走到最后一行时，立刻变成王后、车、象或马——通常变成王后。",
        en_passant="<b>吃过路兵：</b>一个兵向前走两格，正好停在对方的兵旁边时，对方的兵可以在下一步斜着吃掉它，就像它只走了一格一样。",
        label="海报",
    ),
    "zh-hant": dict(
        html_lang="zh-TW", pdf="chessleo-chess-pieces-poster-zh-hant-{size}.pdf", qr=f"{SITE}/zh-hant/", cjk="TC",
        doc_title="國際象棋棋子怎麼走 – ChessLeo",
        brand="ChessLeo Academy · 掛牆海報",
        title="國際象棋棋子怎麼走",
        legend_move="棋子可以走到這裡",
        legend_capture="可以在這裡吃子",
        legend_note="所有棋子怎麼走就怎麼吃——只有兵例外。",
        letter="字母：", none="無", value="分值：", king_value="無可替代",
        names=["國王", "王后", "車", "象", "馬", "兵"],
        letters=["K", "Q", "R", "B", "N", None],
        rules=[
            "向任意方向走一格。絕不能走到被攻擊的格子上。",
            "想走多遠就走多遠：可以直走，也可以斜走。",
            "想走多遠就走多遠：向前、向後或向兩側直走。",
            "想走多遠就走多遠，但只能斜走。它永遠停在同一種顏色的格子上。",
            "走「L」形：直走兩格再橫走一格，或直走一格再橫走兩格。它可以跳過其他棋子。",
            "向前走一格，第一步也可以走兩格。它斜著向前吃子。正前方有棋子擋住時，它就不能前進。",
        ],
        setup="開局擺法", setup_alt="初始局面",
        start="擺好就開始",
        start_text="右下角是淺色格。王后站在和自己同色的格子上：白后在 d1（淺色），黑后在 d8（深色）。白方先走，然後雙方輪流走棋。",
        check_head="將軍、將死和逼和",
        check="<b>將軍：</b>國王受到攻擊，必須馬上解救：移開國王、用棋子擋住，或吃掉進攻的棋子。",
        mate="<b>將死：</b>國王被將軍，而且無法解救。將死對方的一方贏得這盤棋。",
        stalemate="<b>逼和：</b>輪到走棋的一方沒有被將軍，但沒有任何合法的走法。這盤棋以和棋結束。",
        special_head="三條特殊規則",
        castling="<b>王車易位：</b>國王和車在同一步裡移動：國王朝車的方向走兩格，車越過國王，停在它旁邊的格子上。"
                 "只有兩者都還沒走過、中間的格子都空著時才可以。國王此時不能被將軍，不能經過被攻擊的格子，也不能停在被攻擊的格子上。",
        promotion="<b>升變：</b>兵走到最後一行時，立刻變成王后、車、象或馬——通常變成王后。",
        en_passant="<b>吃過路兵：</b>一個兵向前走兩格，正好停在對方的兵旁邊時，對方的兵可以在下一步斜著吃掉它，就像它只走了一格一樣。",
        label="海報",
    ),
}

# Footer line of every printable: who made it, the licence, the date and the page number
FOOTER = {
    "de": dict(by="{label} von ChessLeo Academy",
               licence="Kostenlos für Familie, Schule und Verein. Weitergeben erlaubt. Verkaufen nicht erlaubt, auch "
                       "nicht in geänderter Form.",
               stand="Stand: Dezember 2026", page="Seite {page} von {pages}"),
    "en": dict(by="{label} by ChessLeo Academy",
               licence="Free for families, schools and clubs. Sharing allowed. Selling not allowed, not even in "
                       "modified form.",
               stand="As of December 2026", page="Page {page} of {pages}"),
    "es": dict(by="{label} de ChessLeo Academy",
               licence="Gratis para familias, escuelas y clubes. Se puede compartir. No se permite venderlo, ni "
                       "siquiera modificado.",
               stand="Versión: diciembre de 2026", page="Página {page} de {pages}"),
    "fr": dict(by="{label} de ChessLeo Academy",
               licence="Gratuit pour les familles, les écoles et les clubs. Partage autorisé. Vente interdite, même "
                       "sous une forme modifiée.",
               stand=f"Version{NB}: décembre 2026", page="Page {page} sur {pages}"),
    "tr": dict(by="ChessLeo Academy {label}",
               licence="Aileler, okullar ve kulüpler için ücretsiz. Paylaşmak serbest. Satmak yasak, değiştirilmiş "
                       "hâli de.",
               stand="Sürüm: Aralık 2026", page="Sayfa {page} / {pages}"),
    "zh": dict(by="ChessLeo Academy {label}",
               licence="家庭、学校和俱乐部可免费使用。允许分享。禁止出售，修改后也不得出售。",
               stand="版本：2026\u00a0年\u00a012\u00a0月", page="第 {page} 页，共 {pages} 页"),
    "zh-hant": dict(by="ChessLeo Academy {label}",
                    licence="家庭、學校和社團可免費使用。允許分享。禁止出售，修改後也不得出售。",
                    stand="版本：2026\u00a0年\u00a012\u00a0月", page="第 {page} 頁，共 {pages} 頁"),
}

# Puzzle booklet (German and English). Puzzle names and explanations are in puzzles.py.
BOOKLET = {
    "de": dict(
        html_lang="de", pdf="chessleo-schachraetsel-matt-in-1.pdf", qr=f"{SITE}/ratgeber/schachraetsel-kinder.html",
        preview="raetselheft", label="Rätselheft",
        brand="ChessLeo Academy · Rätselheft zum Ausdrucken",
        title_winter="Schachrätsel für die Winterferien", title_year="Schachrätsel für Kinder",
        sub="24 × Matt in 1 – mit Lösungen",
        bubble="Findest du den einen Zug, der den König mattsetzt? Ich bin Coach Vogel und drücke dir die Daumen!",
        coach_alt="Coach Vogel",
        how_head="So geht’s",
        how=["Schau zuerst, wer am Zug ist: {white} oder {black}.",
             "Suche den Zug, der mattsetzt: Der König steht im Schach und kann sich nicht mehr retten.",
             "Male einen Pfeil auf das Brett oder schreibe den Zug auf die Linie.",
             "Stufe 1 ist leicht, Stufe 2 ist knifflig. Die Lösungen stehen auf der letzten Seite."],
        white="Weiß", black="Schwarz",
        write_head="So schreibt man einen Zug",
        write="Zuerst der Buchstabe der Figur, dann das Feld, auf das sie zieht. Beim Bauern steht nur das Feld.",
        letters=[("K", "König"), ("D", "Dame"), ("T", "Turm"), ("L", "Läufer"), ("S", "Springer"), ("x", "schlägt")],
        example="Beispiel: <b>Td8</b> heißt „Turm zieht nach d8“. Ein <b>#</b> hinter dem Zug heißt Matt.",
        trick_head="Coach Vogels Trick",
        trick="Ein König im Schach hat drei Rettungen: <b>wegziehen</b>, <b>eine Figur dazwischenstellen</b> oder\n"
              "    <b>den Angreifer schlagen</b>. Prüfe bei deinem Zug alle drei. Klappt keine davon, ist es Matt!",
        plan_head="Mein Rätselplan",
        plan_winter="Male für jedes gelöste Rätsel eine Schneeflocke an.",
        plan_year="Male für jedes gelöste Rätsel einen Stern an.",
        levels=[("Stufe 1 – leicht", "Turm, Dame und ihre Helfer"),
                ("Stufe 2 – knifflig", "Springer, Läufer, Bauern und Tricks")],
        find="Finde das Matt in einem Zug.",
        puzzle="Aufgabe {n}", to_move_white="Weiß am Zug", to_move_black="Schwarz am Zug", your_move="Dein Zug:",
        solutions="Lösungen", solutions_hint="Erst selbst probieren, dann nachschauen!",
        black_side=" (Schwarz)", promotion_or="oder",
        more_head="Weiter üben mit Coach Vogel",
        more="Das Poster „So ziehen die Schachfiguren“ und die Schachregeln einfach erklärt gibt es kostenlos auf\n"
             "      <b>chessleo.de</b>. In der App ChessLeo Academy lernen Kinder mit Coach Vogel Schritt für Schritt "
             "Schach, vom\n      ersten Zug bis zum Matt – für iPhone, iPad und Mac, als Einmalkauf ohne Werbung.",
    ),
    "en": dict(
        html_lang="en", pdf="chessleo-chess-puzzles-mate-in-1.pdf", qr=f"{SITE}/en/guide/chess-puzzles-for-kids.html",
        preview="booklet-en", label="Puzzle booklet",
        brand="ChessLeo Academy · Printable puzzle booklet",
        title_winter="Chess Puzzles for the Winter Break", title_year="Chess Puzzles for Kids",
        sub="24 × Mate in 1 – with solutions",
        bubble="Can you find the one move that checkmates the king? I’m Coach Bird, and I’m keeping my fingers crossed "
               "for you!",
        coach_alt="Coach Bird",
        how_head="How it works",
        how=["First see whose turn it is: {white} or {black}.",
             "Look for the move that gives checkmate: the king is in check and can no longer escape.",
             "Draw an arrow on the board or write the move on the line.",
             "Level 1 is easy, Level 2 is tricky. The solutions are on the last page."],
        white="White", black="Black",
        write_head="How to write a move",
        write="First the letter of the piece, then the square it moves to. For a pawn, just the square.",
        letters=[("K", "King"), ("Q", "Queen"), ("R", "Rook"), ("B", "Bishop"), ("N", "Knight"), ("x", "captures")],
        example="Example: <b>Rd8</b> means “rook moves to d8”. A <b>#</b> after the move means checkmate.",
        trick_head="Coach Bird’s trick",
        trick="A king in check has three ways out: <b>move away</b>, <b>put a piece in between</b> or "
              "<b>capture the attacker</b>. Check all three for your move. If none of them works, it’s checkmate!",
        plan_head="My puzzle plan",
        plan_winter="Color in a snowflake for every puzzle you solve.",
        plan_year="Color in a star for every puzzle you solve.",
        levels=[("Level 1 – easy", "Rook, queen and their helpers"),
                ("Level 2 – tricky", "Knight, bishop, pawns and tricks")],
        find="Find the mate in one move.",
        puzzle="Puzzle {n}", to_move_white="White to move", to_move_black="Black to move", your_move="Your move:",
        solutions="Solutions", solutions_hint="Try it yourself first, then look!",
        black_side=" (Black)", promotion_or="or",
        more_head="Keep practicing with Coach Bird",
        more="The poster “How the Chess Pieces Move” and the chess rules explained simply are free at "
             "<b>chessleo.de/en/guide</b>. In the ChessLeo Academy app, Coach Bird teaches children chess step by "
             "step, from the first move to checkmate – for iPhone, iPad and Mac, as a one-time purchase with no ads.",
    ),
}
