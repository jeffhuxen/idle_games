"""Original pixel sprites for Dungeon & Tavern.

Images share their backing store until painted on. Each drawing has a fixed
anchor at the bottom center so movement can also be composed by the scene.
"""

from functools import lru_cache

from PyQt6.QtGui import QImage

from balance import BOSS_EVERY


def _colors(**groups):
    colors = {}
    for chars, values in groups.items():
        for char, color in zip(chars, values.split(), strict=True):
            colors[char] = 0xFF000000 | int(color, 16)
    return colors


_INK = _colors(
    X="180f21",
    W="fffae4",
    Gga="ffed88 ffb941 b9602c",
    Rre="ff7360 e03140 851e36",
    Mms="edfaff a8bfd6 506384",
    Ttf="99fff0 3dd9ba 23788d",
    Ppb="f2b7ff b16bdb 673da2",
    Yyw="ffe0a1 c17a42 713941",
)


def _canvas(w, h):
    image = QImage(w, h, QImage.Format.Format_ARGB32_Premultiplied)
    image.fill(0)
    return image


def _stamp(image, x, y, rows, palette=_INK):
    """Stamp a space-separated set of pixel rows, using dots for negative space."""
    for j, row in enumerate(rows.split(), y):
        if 0 <= j < image.height():
            for i, pixel in enumerate(row, x):
                if pixel != "." and 0 <= i < image.width():
                    image.setPixel(i, j, palette[pixel])


# The first four entries of each palette dress Steve, Pip, Jun and Bea.
_HAIR = ("ffd576 d17733 853c32", "804640 522b39 2b2035", "fc8555 ac3645 54223e",
         "fff7df d4c4ba 886983", "96eaf0 5282b4 393867", "ffa6bb dc516b 8a314d",
         "d7caee 9984c5 52408c")
_SKIN = ("ffda99 f19661 b15849", "eeaa71 bd6445 783948", "ffe0b5 f4af82 bd6760",
         "ffcf98 e79470 994946", "bd785e 974d48 632e40")
_CLOTH = ("74b8d8 4975a0 2e385a", "a3f78a 44b37e 22716a", "ffb955 c36934 7c3642",
          "ff99a3 cb4762 852b4b", "badfff 5b75cf 474487", "ffa2ee b150b0 653b84")
_SCARF = ("ff7861 ed2a42 951933", "ffdf68 f58a39 b44235", "95fff2 28cab6 216885",
          "fff7d2 ffd390 ce7963", "ddb7ff 935cdb 623786", "e6ff8c 9ad54e 4c8b51")


def _wardrobe(portrait):
    if portrait in (-1, 0, 1, 2):
        hair = skin = coat = scarf = 3 if portrait == -1 else portrait
    else:
        # Vary several traits independently for later generations.
        hair = (portrait * 3) % len(_HAIR)
        skin = (portrait + 1) % len(_SKIN)
        coat = (portrait + portrait // 3) % len(_CLOTH)
        scarf = (portrait // 2 + 1) % len(_SCARF)
    return _INK | _colors(Hhd=_HAIR[hair], Fku=_SKIN[skin],
                          Ccn=_CLOTH[coat], Llo=_SCARF[scarf])


_HEADS = {
    "barbarian": """
        .....XXXXXXX
        ...XXmMMmmmmXX
        ..XsmMMmssmmmX
        X.XsmMmmmsmmmX.X
        XYXsmMmmmmmmsXYX
        XWYXsmsgagssXYWX
        .XYXgggGGgggXyX
        ..XsmmsmmsmmsX
        ..XhhdkFFFFFkX
        ..XkhFkXFFXFkX
        ..XuhkkXFFXkuX
        ...XdhhkkkhuX
        ....XhhhddhX
    """,
    "scout": """
        .XXX
        .XLlXX
        ..XlloX.XXXXX
        ...XloXXCCcccXX
        ..XXlncCCccccccX
        .XcclcCcccnnnnnXX
        .XncccnnnnhHhhddX
        XnccnnnhhhhdhhdX
        XncncndhhdkFFFkX
        .XnccdkhkFXFFXkX
        .XnccdukFkXFFXkX
        ..XnncdhukkFkkuX
        ...XXnnhdkkkkXX
    """,
    "smith": """
        ..XXXXX
        .XHHhhhX
        XHHhhhhXXXXXX
        XhhhhdhHHHhhhX
        .XhddhHhhhhdhhX
        .XddhhdgggddgggX
        ..XhhdgMTtggaTtgX
        ..XdddgTtfggaTfgX
        ..XhhddgggkkgggX
        ..XuhhkkFXFFFXkX
        ..XdhhkkFXFFFXkX
        ..XhdhkuukFFkkuX
        ...XdddukkkkkXX
    """,
    "keeper": """
        ..XXXX
        .XHHHhX
        XHHhhhdXXXXX
        XHhhhlhHHHHhXX
        .XddlhHHHHhhhdX
        ..XlhHHHhhhdhhX
        ..XhHHhhhhdFkhX
        .XhHhhhdFFFFFkX
        .XhhhdkFhhFFhhX
        .XhkhkkFFXFFFXkX
        .XduhkkFFXFFFXuX
        ..XdhkkuFFwwkuX
        ...XdhhkkkkkuX
    """,
}


@lru_cache(maxsize=512)
def hero(portrait, role, rank, pose, frame):
    """A 20 × 26 right-facing character. The cycle has eight frames."""
    pic = _canvas(20, 26)
    palette = _wardrobe(portrait)
    frame %= 8
    walking = pose == "walk"
    sitting = pose == "rest"
    fighting = pose == "fight"
    working = pose == "work"
    lunge = fighting and frame in (3, 4)
    tilt = sitting and frame in (4, 5, 6)
    x = 2 + int(lunge)
    bounce = (frame % 4 in (1, 2) if walking else frame in (4, 5, 6))
    y = 3 if sitting else 1 - int(bounce)
    if fighting:
        y = int(frame in (1, 2, 5))

    def draw(dx, dy, rows):
        _stamp(pic, x + dx, y + dy, rows, palette)

    # Feet are fixed to the ground while the head, shoulders & pack bob.
    if sitting:
        _stamp(pic, 4, 20, "XXXXXXXXXX XyywyywywX .XyXXXXwX .XyX..XwX .XwX..XwX .XXX..XXX")
    elif (walking and frame % 4 == 2) or lunge:
        _stamp(pic, 2, 21, "...XXXXXXXXXX ..XccnXXcccnX .XyywX..XyywXXX XwwwyX..XyyyywX .XXXX...XXXXXXX", palette)
    elif walking and frame % 4 == 1:
        _stamp(pic, 3, 21, "...XXXXXXXXX .XXcnX.XcnX XywwX..XwwX .XXX...XyyywX .......XXXXXX", palette)
    elif walking and frame % 4 == 3:
        _stamp(pic, 4, 21, ".XXXXXXXXX .XcnXXcnXX .XwwXXyywwX .XyyywXXXX .XXXXX", palette)
    else:
        _stamp(pic, 4, 21, ".XXXXXXXXX .XcnXXcnnX .XwwXXywwX .XyyyXXyyywX .XXXXXXXXXXX", palette)

    if not sitting and not working:
        draw(0, 12, ".XXXX XYYYYX XyYYyX XwwwwX XygYyX XywwyX XwwwwX .XXXX")
        if role != "keeper":
            draw(-1, 11 + int(frame % 4 == 1), ".XXXXXX XMYyyywX XmywywwX .XXXXXX")
    draw(3, 12, """
        ..XXXXXXX
        .XccCcCcCX
        XcccccCccnX
        XcncccnccnX
        XcncccnccnX
        XnnnnnnnnnX
        XwwwyGgywwX
        XncncncncnX
        XcnnnncnnnX
        .XXXXXXXXX
    """)
    if rank:
        # Padded shoulders → steel → gold edging → plate → jeweled clasp.
        draw(2, 14, "XXXXXX XMMmmX XmmsmsX .XXXXX")
    if rank >= 2:
        draw(8, 14, "MMmmm mMmms sssms")
    if rank >= 3:
        draw(2, 15, "XGGggX .gmmmg .aggga")
    if rank >= 4:
        draw(4, 19, "MMmasMMms msmgsmsss")
    if role == "keeper" or working:
        draw(7, 14, ".YWY. .YMY. YWWWY YWywY YYYYY WYyYY YYyyY")
    hand = -1 if walking and frame < 4 else 0
    draw(3 + hand, 16, "XcnX XyywX XwgwX XFFkX .XXX")
    if rank >= 2:
        draw(4 + hand, 18, "Mmm")
    if fighting:
        if lunge:
            draw(12, 12, "...XX ..XFX .XFFX XywkX XwXX")
            draw(15, 9, "W G .W")
            draw(13, 9, "G")
        elif frame == 2:
            draw(10, 14, "XXXX XFFkX XwwX .XX")
        else:
            draw(13, 14, ".XX XFFX XkkX XywX .XX")
    elif working or sitting:
        shift = -int(frame in (2, 3, 4))
        draw(12 + shift, 13 + shift, "XXXXXX XWWWMX XGgywX XggywX XkkaXX .XXX")
        if working:
            draw(10 + int(frame < 4), 15, "XWWX XMYX XkkX .XX")
    else:
        draw(12 - hand, 16, "XcX XyX XkX XXX")
    if sitting:
        draw(7, 16, "XXXXXXX XnnncnX XwwwXwwX .XyXXywX .XyyXyywX .XwwXwwwX .XXXXXXXX")
    if role != "keeper":
        draw(-2, 11 - int(frame in (2, 3, 4)), ".XXXXX XLLlllXX .XolllllX XlloXXXX .XXX")
    draw(0, int(tilt), _HEADS[role])
    if portrait >= 3:
        detail = portrait // 2 % 4
        if detail == 0:
            draw(3, 6 + int(tilt), "XGX gTg .g")
        elif detail == 1:
            draw(11, 1 + int(tilt), "XX.X XGgX XggX")
        elif detail == 2:
            draw(5, 10 + int(tilt), "gg .G")
    if tilt or (not fighting and frame == 7):
        px = {"barbarian": 7, "scout": 10, "smith": 9, "keeper": 9}[role]
        stride = 3 if role in ("barbarian", "scout") else 4
        for eye in (px, px + stride):
            draw(eye, 9 + int(tilt), "F XX")
    draw(3, 12 + int(tilt), "XLLLLllllloX .XolllllooX ..XXoooXX")
    if rank >= 5:
        draw(7, 13 + int(tilt), ".GGG. GTtfg .gag.")
    return pic

# Small, outlined shapes remain readable directly over a room.
_ICONS = {
    "gold": """
        ....XXXX
        ..XXWGGGXX
        .XWGGgggggX
        .XWGgaaaGgX
        XWGgaGGggagX
        XGGgaGggaagX
        XGggaGggaagX
        XggggaaaaagX
        .XggGgggagX
        .XaggggaaX
        ..XXaaaXX
        ....XXX
    """,
    "ore": """
        .....XXX
        ....XMMmX
        ..XXWsMMmX
        .XWMmssmmX
        .XMMmmsssmX
        XMmMsmsmmmsX
        XmmmsmMMmmsX
        XsmssmMmmssX
        .XsssmmsmsX
        ..XssssssX
        ...XXXXXX
    """,
    "pack": """
        ...XXXXX
        ..XyXXXyX
        .XYYYYYYyX
        .XyyyYyyyX
        .XwwGGwwwX
        XXywggwyyXX
        XyXXwwXXXyX
        XyXYyyywXyX
        XwXywgywXwX
        XwXywwwyXwX
        .XwwwwwwwX
        ..XXXXXXX
    """,
    "power": """
        ......XXXXX
        .....XGGGgX
        .....XGGgX
        ....XGGgX
        ...XGGgXXX
        ..XGGGGGGgX
        .XggggGGgX
        .XXXXGGgX
        ....XGgX
        ...XGgX
        ..XggX
        ..XXX
    """,
    "clock": """
        ....XXXX
        ..XXMMMMXX
        .XMTffffTmX
        .XTffWfffmX
        XMfffWffffmX
        XMfffWffffmX
        XMfffWWWffmX
        XMffffffffmX
        .XMffffffmX
        .XmmffffmmX
        ..XXmmmmXX
        ....XXXX
    """,
    "crown": """
        .....XX
        ....XGGX
        XX..XGgX..XX
        XGX.XGgX.XGX
        XGGXGGggXGgX
        XGGGGrrggggX
        .XgggRrgggX
        .XgaaaaaggX
        .XWGGGGGGgX
        .XggggggggX
        ..XXXXXXXX
    """,
    "inkwell": """
        .........XX
        ........XMX
        .......XMMX
        ......XMMmX
        ..XXXXMmmX
        .XGGGGGX
        ..XbpbX
        .XPpppbX
        XPpbbbbpX
        XpbbXXbpX
        .XbbbbbX
        ..XXXXX
    """,
    "ladle": """
        ........XXX
        .......XWGX
        .......XgX
        ......XgX
        ......XMX
        .....XMX
        .XXXXMX
        XWMMMmX
        XMmmmsX
        .XmssX
        ..XXX
    """,
    "lantern": """
        ....XXXX
        ...XgXXgX
        ...XyyyyX
        ..XggggggX
        .XyyyyyyyyX
        ..XgGGGGgX
        ..XyGWWGyX
        ..XyGWWGyX
        ..XggGGggX
        .XyyyyyyyyX
        ..XggggggX
        ...XXXXXX
    """,
    "book": """
        ...XXXXXXX
        ..XgRRRRRrX
        .XggrrrrreX
        .XygrGrGreX
        .XygrrrrreX
        .XygrGGGreX
        .XygrrrrreX
        .XyeeeeeeX
        .XWWWWWYWX
        .XYYttYYyX
        ..XXtfXXX
        ....f
    """,
    "coat": """
        ..XXX..XXX
        .XMMmXXmMmX
        XMMsMmmMssmX
        XmmsmMMmssmX
        .XXsmGGmsXX
        ..XsmgsmsX
        ..XsmmsmsX
        ..XggGGggX
        ..XsmssmsX
        .XMMmsXmmmX
        .XsssXXsssX
        ..XXX..XXX
    """,
    "mug": """
        ..XXXX
        .XWWWWXX
        XWWMWWWWX
        XWMgWMggXXX
        XGagMgagXyX
        XGagggagX.X
        XGagggagXyX
        XGagggagXX
        XggggggaX
        XMMMMMmmX
        .XXXXXXX
    """,
    "heart": """
        ............
        ..XXX..XXX
        .XRRrXXRRrX
        XRWRrrrRrrrX
        XWWrrrrrrreX
        XRrrrrrrrreX
        .XRrrrrrreX
        ..XrrrrreX
        ...XrrreX
        ....XreX
        .....XX
    """,
    "party": """
        ............
        ....XXX
        ...XWWWX.XX
        ...XWWWXXttX
        ...XWMMXXtfX
        ....XXX..XX
        ...XMMMX.ttX
        ..XWWWWWXttX
        .XWWWWWMXtfX
        .XMMMMMmXffX
        ..XXXXXX.XX
    """,
    "stairs": """
        ........XXXX
        .......XMMMX
        .....XXXmsmX
        ....XMMMmssX
        ...XXmsssssX
        ..XMMmsssssX
        ..XmsssssssX
        .XXmsssssssX
        XMMmsssssssX
        XmsssssssssX
        XXXXXXXXXXXX
    """,
    "anvil": """
        ............
        .....XXXXXXX
        XXXX.XMMMMMX
        XMMmXMMMMMmX
        .XmmmmmmmmmX
        ..XsssssssX
        ...XXsssXX
        ....XmsmX
        ..XXmmmmsXX
        .XMMmmmmmmX
        .XssssssssX
        ..XXXXXXXX
    """,
    "door": """
        ...XXXXX
        ..XyyyyyX
        .XyywwwwwX
        XyywywywywX
        XywywywywwX
        XywywywywwX
        XywywywGGwX
        XywywywggwX
        XywywywywwX
        XywywywywwX
        XywywywywwX
        XXXXXXXXXXX
    """,
    "star": """
        .....XX
        ....XGGX
        ....XGGX
        .XXXGGGGXXX
        XWWGGGGGGggX
        .XGGGGGGggX
        ..XGGGGggX
        ..XgGGgggX
        .XgggXXgggX
        .XggX..XggX
        .XXX....XXX
    """,
    "bed": """
        ............
        .XX
        XyyX
        XyyXXX....X
        XyyXMMXXXXyX
        XyyXWMRRRRyX
        XyyXXrrrrryX
        XyyyyyyyyyyX
        XywXXXXXXXwX
        XywX.....XwX
        .XX.......X
    """,
    "gear": """
        .....XX
        .XX.XMmX.XX
        XMmXMMMMXMMX
        .XMMMMMMMMX
        .XMmmXXmmMX
        XMMMXXXXMMmX
        XMMMXXXXMMmX
        .XMmmXXmmMX
        .XmMMMMMMmX
        XmMXmmmmXmmX
        .XX.XmmX.XX
        .....XX
    """,
}


@lru_cache(maxsize=32)
def icon(name):
    pic = _canvas(12, 12)
    _stamp(pic, 0, 0, _ICONS[name])
    return pic


def _cellar(draw, frame, alternate):
    if not alternate:
        # Jelly with a bubble that detaches and pops.
        bob = int(2 <= frame < 6)
        if frame < 6:
            draw(18, 15 - frame, ".tT. t.ff .tf." if frame < 5 else "T..t .... t..f")
        draw(6, 19 + bob, """
            ......XXXXXXX
            ....XXtTTTTttXX
            ...XtTTWWTttttfX
            ..XtTTWttttttttX
            ..XttttttttttttfX
            .XttXXttttXXttttX
            .XttXXttttXXttttfX
            XtttXXttttXXtttttfX
            XttfttfttfttttfTtfX
            XfttttffffttttttffX
            XffttttttttttfffTfX
            XfffffffffffffffffX
            .XffXXXXfffXXXfffX
            ..XX....XXX...XXX
        """)
    else:
        low = frame % 4 in (1, 2)
        wing = (".....XX ...XXpX ..XpppX .XpbbpX XbbXbbX XbX.XbX XX...XX"
                if low else "XX XpXX XpppXX XpbpppX .XbXbbX ..X.XbX .....XX")
        draw(1, 17 if low else 12, wing)
        draw(20, 17 if low else 12, " ".join(row.ljust(7, ".")[::-1] for row in wing.split()))
        draw(6, 12 - int(low), """
            XX...........XX
            XpXX.......XXpX
            XpppXXXXXXXpppX
            .XpppPPppppppX
            .XpbppppppbbpX
            XbbbbpppbbbbbbX
            XbXGGXbXGGXbbbX
            XbbggbbbggbbbbX
            XbbbXXXXXbbbbbX
            .XbbWXXXWbbbbX
            ..XbMbbbMbbbX
            ...XXbbbbbXX
            .....XXXXX
        """)


def _archive(draw, frame, alternate):
    y = 10 + (0, 1, 1, 1, 0, -1, -1, -1)[frame]
    if alternate:
        draw(5, y, """
            ......XXXXXX
            ....XXTTTTTTXX
            ...XTWTttttttTX
            ..XTWttttttfttfX
            .XTWttttttttttffX
            .XttttffffttttttX
            XtfffTTTTTtffftttX
            XffftTWWMMtfffftfX
            XtfftWXXMMtfffttfX
            XtfftWXgMMtffftffX
            .XfftTMMMTtfffffX
            .XfbbtTTTtbbbbbfX
            XbbppbbbbbbbbbbbbX
            XbpXXbpbbXXbbppbbX
            .XX..XbbX..XbbXXbX
        """)
        for k in range(4):
            x = 6 + 4*k
            draw(x, y+14, "p. p. .p .b b." if (k + frame // 2) % 2 else ".p .p p. b. .b")
    else:
        draw(4, y, """
            .......XX
            .....XXGGXX
            ...XXGgggggXX
            .XXGggRRRRRrgXX
            XggyrrrrrrrreegX
            XggRrrrreeeerreX
            XggeeerrGGggerrX
            XgrGggrrGGggeraX
            XgrgggerrrreeeaX
            XgrrrrrreeaaYYYX
            XgreaayyyMMMWYYX
            XYYYMMWXXXXXXWWX
            XWWMXXMXXXXXXXMX
            XXMXXXXXXXXXXXYX
            XXYXXXXXXXXWWYYX
            XWMWXXXXXYYYYrrX
            XYYYYYYYYrrreeeX
            XGrrrrrrreeeeXX
            .XeeeeeeeXXXX
            ..XXXXXXX
        """)
        draw(17, y+14, "Tt ttf ttf fff" if frame < 4 else "Tt ttf .ttf .fff")


def _kitchen(draw, frame, alternate):
    high = frame % 4 in (1, 2)
    if alternate:
        draw(8, 10 if high else 12, ".......R ......Rr ......RrR ...R.rrRr ..RrrRrrrR ..rRrGGrRR ..rRGGggRr")
        draw(6, 16, """
            .....XXXXggrX
            ...XXrRRGGGRrX
            ..XrRGGGgggRRrX
            .XrRGggggggggrX
            .XGGggggggggggrX
            .XGgXXgggXXgggrX
            XGgggXXgXXggggRrX
            XGgagggggggaggrrX
            XgggggXXXgggggrrX
            XrggaagggaagggRrX
            .XrggggggggggRreX
            .XrrggggggggRreX
            ..XrrRRRRRRrreX
            ...XrrrreeeeXX
            ....XXXXXX
        """)
        draw(10, 30, "..rRrRRr...rrr .rreeeerreeer rrrr....rr")
    else:
        draw(3, 18, """
            ......XXXXXXXXXX
            ....XXggRRGGrrgaXX
            ...XYYgggggggggYYyX
            XX.XyyyaaaaaaaayyyX.XX
            XyXXwwwwwwwwwwwwwwXXyX
            XwyyaaaayyyyyyyyyaaywX
            .XXyXXyyyaXXyaaaaawXX
            ...XGGaaaaGGaaaaawwX
            ...XwwaaaaaaawwwwwwX
            ...XwaaaaaaaaawwwwwX
            ....XwwwwwwwwwwwwwX
            .....XXwwwwwwwwwXX
            ....XyyXXXXXXXXyyX
            ....XwwX......XwwX
            ....XXXX......XXXX
        """)
        draw(7, 11 - int(high), "......XXXX ......XyyX ....XXyyyyXX ..XXggggggggXX .XgggyyyyyyyygX XyyyyyyyyyyyyyyX XwwwwwwwwwwwwwwX")
        draw(6, 8 + frame % 3, ".M M. .M")


def _king(draw, frame):
    y = int(frame in (2, 3, 4))
    # Crimson ermine lined cloak. A raised bony hand conjures a spirit.
    draw(4, 16, """
        .......XXXXXXXXXX
        .....XXeeeerrrrrrXX
        ....XrrRRrrrrrrrrerX
        ...XrRRRrrrrrrrrrrerX
        ..XrRrreerrrrerrrrrerX
        ..XrrreXeerreerrrrrerX
        ..XrreXmXeeeXXerrrrrerX
        .XrreXWMXXMXMWXerrrrerX
        .XrreXmmWWMmmMXeerreerX
        XrreXWMXmmXXmMWXerreeerX
        XrreXmmXmmXXmmmXerreeerX
        XreXmWWXMXmXmMWXeereeerX
        XeeXssssXXsXsssXeeereeerX
        XeXWWMXXXXXXWMMXXeeereerX
        XWWMMMXXXXWWMMMXXXeeeeerX
        XmmmmmXXXXmmmmmXXXXXXXXXX
        XXXXXX....XXXXX
    """)
    draw(5, y, """
        ........XX
        ...XX..XGGX...XX
        ..XGGX.XGgX..XGGX
        ..XgggXGGggXXGGgX
        ..XgGggGGggggggaX
        ...XGGgTTgggGgaX
        ...XgggttgggaaaX
        ..XXGGGGGGGGGGgXX
        .XWWWWWWWWWWMMmmmX
        XWWWWWMMWWWWWWMMmmX
        XWMMWWWWWWWWWWMMMmmX
        XMXXXMWMXXXXXWMMMmmX
        XXXXTXMXTTXXXWWMMmmX
        XXXttXXXttXXWMMMmmX
        XMXsXWMXsXXWMMMmmX
        .XMMWXmWMMMWMmmXX
        ..XWMWMWWWWMmXX
        ...XWXWXWXMXX
        ...XMMMMMMmXX
        ..XWXXXXXXWWMX
        .XMWMMMMMMWMMWX
        ..XMMXXggXXMmXX
        ...XXgGTTGgXX
        .....XgttgX
        ......XggX
        .......XX
    """)
    draw(16, 20+y, ".....XXXX ...XXWMWmX ..XMWXWMMmX .XWMMWMXXX .XmmXXXmmX ..XX..XMMX .....XMWMmX .....XMXMmX ......XXX")
    draw(0, 19 + y, "X.X.X XMXMX XXMXMXX XMMMMmX .XmMMX..XX ..XXmXXMmX ...XmMmXX ....XXX")
    draw(0, 11 + frame % 3, "...T ..Tt t.tTf tTTtt tTWTt .ftf")


def _eater(draw, frame):
    y = int(frame in (3, 4, 5))
    bend = int(frame in (1, 2, 3))
    draw(0, 19+bend, """
        ..XXX..............XXXXX..XXX
        .XpPpX............XpppppXXpPX
        XppXX............XppbbbpXXppX
        XpbX.............XbbXXXXpbpbX
        XbpXX...XXXXXXXXXXbX..XbppbX
        .XbppXXXpppppppppbX....XXXX
        ..XXXppppbbbbbbbbX
        ...XppbbbppppppppbXX
        ..XppbpPPppbbbbpppppXX
        ..XpbXpppbbXXXXbbpppppXXX
        .XppXXpbbXX....XXbppbppppXX
        .XbbXbbXX........XbbbXXXXbbX
        .XXXXXX...........XXX....XX
    """)
    draw(2, 2 + y, """
        ........XXXXXXXXX
        ......XXpPPPPPPppXX
        .....XpPPPPPpppppppX
        ....XPWWPpppppppPbppX
        ...XPWWppppppppppbbbpX
        ..XpWPppppppppppppbbpX
        ..XPpppbbbbbbpppPppbbpX
        .XPppbbXXXXXXbbpppppbbX
        .XppbXXggGGggXXbppppbbX
        XppbXggGGWWWGGgXbppPpbbX
        XpbXgGGGXXWWGGggXbpppbbX
        XpbXgGGXXXWGGGggXbpppbbX
        XpbXgGGXXXGGGGggXbppbbX
        XpbXgGGXXXGGGgggXbppbbX
        XppbXgggXXGGgggXbppbbbX
        .XppbXXggggggXXbppbbbX
        .XbppbbXXXXXXbbppbbbbX
        ..XbpppbbbbbbpppbbbXX
        ...XbbppppppppbbbXX
        ...XbbbpppppbbbbbX
        ..XbbbpppbpppbbbbX
        ..XbbppbbbppppbbbbX
        .XbbppbbXbbppppbppbX
        .XbppbbX.XbbpppbppbX
    """)
    draw(8, 24-bend, """
        ..XppbX..XbppbX
        .XppbX....XbppbX
        XppbbX....XbbppbX
        XppbX......XbppbX
        XppbX.......XbpbbXXX
        XbpbbXXX.....XbpppppX
        .XbpppppX.....XbbbbX
        ..XbbbbX.......XXXX
        ...XXXX
    """)


def _cook(draw, frame):
    bob = int(frame in (2, 3, 4))
    draw(6, 22, """
        ..XXXXXXXXXXXXXXXX
        .XMMWWWWMMWWWWMMMMX
        XMMWWWXWMMXWWWWMMmmX
        XMMWWWWMMMWWWWMMMmmX
        XMMWWWXMMMXWWMMMMmmX
        XMWWWMMMMMMMMMMMMmmX
        XMMMMMMMMMMMMMmmmmmsX
        .XmmmmmmmmmssssssssX
        ..XXwwwwXXXXXwwwwXX
        .XwwwwwXX..XwwwwX
        .XXXXXXX...XXXXXX
    """)
    draw(5, bob, """
        ........XXXXXXX
        ......XXWWWWWWWXXX
        ..XXXXWWWWWWWWWWWWXX
        .XWWWWWWWWWWWWWWWWWMX
        XWWWWWWWWWWWWWWMMMMMmX
        XWWWWWWWWWWWWMMMMMMmmX
        XMMWWWWMMMMWMmMMmmmXX
        .XMMMmMMWMMmMMmmXXX
        ..XXXmMMMMMmMMMMmmX
        ...XMMMMMMMMMmmmmmX
        ...XmmmmmmmmmmssssX
        ...XrrrrrrRRrreeeeX
        ..XGGGgggggggggrrrX
        ..XgXXGgggGXXgggrrX
        ..XggXXgggXXggggrreX
        ..XggGGgggGGgggggrrX
        ..XrrrrrrrRRrrgggrrX
        .XwXwwwwwrwwwwwggwwX
        .XwwwwXXXwwwwwwwwwX
        ..XXXGgGGXXXXwwwwXX
        ....XgggggrrrXXXX
        ...XrrrrrrRRrrrrrrX
        ..XrrreeeeerreeeeX
        ...XXXrrrrXrrXXXX
    """)
    draw(18, 21+bob, "..XXXXX .XWWMMMX XWMMWMMX XMMmmmmmX .XXggggX ..XrrreX ...XXX")
    draw(0, 13 - 2*bob, """
        ..XXX
        ..XGX
        ..XgX
        ..XMX
        ..XMX
        ..XMX
        ..XMX
        ..XMX.XXX
        .XgggXWWMX
        .XgggWMWmX
        ..XMXMMXX
        ..XMX
        ..XMX
        XWMMmmX
        XMMmmmX
        .XmmmX
        ..XXX
    """)


@lru_cache(maxsize=128)
def _monster(region, boss, alternate, frame):
    pic = _canvas(30, 34)

    def draw(x, y, rows):
        _stamp(pic, x, y, rows)

    if boss:
        (_king, _eater, _cook)[region](draw, frame)
    else:
        (_cellar, _archive, _kitchen)[region](draw, frame, alternate)
    return pic


def enemy(floor, frame):
    """30 × 34 encounter, facing left. The three regions repeat every 15 rooms."""
    region = ((floor - 1) // BOSS_EVERY) % 3
    return _monster(region, floor % BOSS_EVERY == 0, floor % 2 == 0, frame % 8)
