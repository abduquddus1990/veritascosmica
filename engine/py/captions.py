"""ASS (libass) grafika qatlami — tez, keskin, ffmpeg ichida chiziladi.

  * karaoke subtitr: 2–3 so'zli sahifa, aytilayotgan so'z sariq va kattaroq; raqamlar va emph so'zlar doim aksent
  * hook sarlavha (ep.hook_text) — birinchi 0–3 s, tepada, katta
  * callout — katta raqam/fakt kartochkasi ("690,000 KM/H" + izoh), aniq so'z paytida chiqadi
  * kredit — har shot o'z manbasini ko'rsatadi (CC BY talabi)
  * bob nomi (uzun video), CTA, brend belgisi
Xavfsiz zona (Shorts): tepa ~10%, past ~20%, o'ng ~12% da muhim matn yo'q.
"""
import re

YEL, WHITE, CYAN = "&H0035D7FF", "&H00FFFFFF", "&H00F5E36A"


def ts(t):
    t = max(0, t)
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def esc(s):
    return s.replace("{", "(").replace("}", ")").replace("\n", "\\N")


def _norm(w):
    return re.sub(r"[^\w']", "", w.lower())


def build(ep, tl, shots, W, H, path):
    short = ep["format"] == "short"
    u = W / 1080 if short else H / 1080
    cap_font, cap_fs = ("Anton", round(96 * u)) if short else ("Inter", round(54 * u))
    cap_y = round(H * (0.655 if short else 0.885))
    styles = [
        f"Style: Cap,{cap_font},{cap_fs},{WHITE},{WHITE},&H00000000,&H96000000,{0 if short else -1},0,0,0,100,100,{1 if short else 0},0,1,{round((6 if short else 3.5) * u)},{round((2 if short else 1.5) * u)},5,40,40,0,1",
        f"Style: Hook,Anton,{round((118 if short else 96) * u)},{WHITE},{WHITE},&H00000000,&HA0000000,0,0,0,0,100,100,1,0,1,{round(7 * u)},{round(3 * u)},5,60,60,0,1",
        f"Style: Big,Anton,{round((150 if short else 120) * u)},{YEL},{WHITE},&H00000000,&HA0000000,0,0,0,0,100,100,1,0,1,{round(8 * u)},{round(3 * u)},5,40,40,0,1",
        f"Style: Sub,Inter,{round((44 if short else 38) * u)},{WHITE},{WHITE},&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,{round(3 * u)},{round(1 * u)},5,60,60,0,1",
        f"Style: Credit,Inter,{round((24 if short else 22) * u)},&H40FFFFFF,{WHITE},&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,{round(1.5 * u)},0,7,0,0,0,1",
        f"Style: Chapter,Inter,{round(34 * u)},{WHITE},{WHITE},&H00000000,&H80000000,-1,0,0,0,100,100,3,0,1,{round(2 * u)},0,7,0,0,0,1",
        f"Style: Cta,Inter,{round((40 if short else 34) * u)},&H20FFFFFF,{WHITE},&H00000000,&H80000000,0,-1,0,0,100,100,1,0,1,{round(2 * u)},0,5,40,40,0,1",
        f"Style: Brand,Inter,{round(24 * u)},&H60FFFFFF,{WHITE},&H00000000,&H00000000,-1,0,0,0,100,100,4,0,1,{round(1.2 * u)},0,9,0,0,0,1",
    ]
    ev = []

    def add(start, end, style, text, layer=0):
        if end > start:
            ev.append(f"Dialogue: {layer},{ts(start)},{ts(end)},{style},,0,0,0,,{text}")

    # --- karaoke subtitr
    if ep.get("captions", True):
        maxw, maxc = (3, 16) if short else (6, 34)
        for sec, src in zip(tl["sections"], ep["sections"]):
            emph = {_norm(x) for x in src.get("emph", []) for x in x.split()}
            words = sec["words"]
            pages, cur = [], []
            for w in words:
                cur.append(w)
                txt = " ".join(x["w"] for x in cur)
                if len(cur) >= maxw or len(txt) >= maxc or re.search(r"[.!?;:,]$", w["w"]):
                    pages.append(cur)
                    cur = []
            if cur:
                pages.append(cur)
            for pi, pg in enumerate(pages):
                pend = pages[pi + 1][0]["s"] if pi + 1 < len(pages) else min(sec["end"] + 0.25, pg[-1]["e"] + 0.6)
                for wi, w in enumerate(pg):
                    a = w["s"]
                    b = pg[wi + 1]["s"] if wi + 1 < len(pg) else pend
                    parts = []
                    for wj, x in enumerate(pg):
                        t = x["w"].upper() if short else x["w"]
                        t = esc(t.rstrip(",;") if short else t)
                        is_acc = _norm(x["w"]) in emph or re.search(r"\d", x["w"])
                        if wj == wi:
                            parts.append(f"{{\\c{YEL}\\fscx112\\fscy112}}{t}{{\\c{WHITE}\\fscx100\\fscy100}}")
                        elif is_acc:
                            parts.append(f"{{\\c{CYAN}}}{t}{{\\c{WHITE}}}")
                        else:
                            parts.append(t)
                    pop = "\\fscx90\\fscy90\\t(0,70,\\fscx100\\fscy100)" if wi == 0 else ""
                    add(a, b, "Cap", f"{{\\pos({W//2},{cap_y}){pop}}}" + " ".join(parts), 2)

    # --- hook sarlavha (tomoshabinni birinchi soniyada ushlaydi)
    if ep.get("hook_text"):
        first = tl["sections"][0]
        hook_end = max(2.4, min(first["end"] + 0.2, 3.6))
        y = round(H * (0.20 if short else 0.16))
        add(0, hook_end, "Hook", f"{{\\pos({W//2},{y})\\fad(0,180)\\fscx118\\fscy118\\t(0,160,\\fscx100\\fscy100)}}" + esc(ep["hook_text"].upper()), 3)

    # --- callout kartochkalar
    for sec, src in zip(tl["sections"], ep["sections"]):
        for co in src.get("callouts", []):
            at = sec["start"]
            if "word" in co:
                key = _norm(str(co["word"]))
                hit = next((w for w in sec["words"] if _norm(w["w"]) == key), None)
                at = hit["s"] if hit else at
            at += co.get("offset", 0)
            d = co.get("dur", 2.4)
            y = round(H * (0.40 if short else 0.42))
            add(at, at + d, "Big", f"{{\\pos({W//2},{y})\\fad(60,200)\\fscx70\\fscy70\\t(0,140,\\fscx104\\fscy104)\\t(140,260,\\fscx100\\fscy100)}}" + esc(co["text"].upper()), 4)
            if co.get("sub"):
                add(at + 0.12, at + d, "Sub", f"{{\\pos({W//2},{y + round(H * (0.065 if short else 0.08))})\\fad(120,200)}}" + esc(co["sub"]), 4)

    # --- kreditlar (har shot ostida)
    cx, cy = (round(W * 0.06), round(H * 0.105)) if short else (round(W * 0.025), round(H * 0.93))
    for s in shots:
        txt = " · ".join(x for x in (s.get("label"), ("Credit: " + s["credit"]) if s.get("credit") else "") if x)
        if txt:   # label: "Artist's impression" / "Simulation" / "Not to scale" — ilmiy halollik
            add(s["t0"], s["t0"] + s["dur"], "Credit", f"{{\\pos({cx},{cy})}}" + esc(txt), 1)

    # --- bob nomlari (uzun video)
    if not short:
        for sec, src in zip(tl["sections"], ep["sections"]):
            if src.get("chapter"):
                add(sec["start"] + 0.3, sec["start"] + 4.0, "Chapter", f"{{\\pos({round(W*0.04)},{round(H*0.06)})\\fad(300,400)}}" + esc(src["chapter"].upper()), 3)
        add(0, tl["duration"] + 6, "Brand", f"{{\\pos({round(W*0.975)},{round(H*0.04)})}}VERITAS COSMICA", 1)

    # --- CTA
    if ep.get("cta", True):
        dur = tl["duration"]
        if short:
            mid = dur * 0.45
            add(mid, mid + 2.6, "Cta", f"{{\\pos({W//2},{round(H*0.775)})\\fad(250,300)}}Like if this surprised you", 1)
            add(dur - 0.2, dur + 1.6, "Cta", f"{{\\pos({W//2},{round(H*0.30)})\\fad(200,0)}}Follow for more of the universe", 3)
        else:
            for a in (dur * 0.12, dur * 0.55):
                add(a, a + 5, "Cta", f"{{\\pos({W//2},{round(H*0.12)})\\fad(400,400)}}Subscribe for the universe nobody shows you", 1)

    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
{chr(10).join(styles)}

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    path.write_text(head + "\n".join(ev) + "\n", encoding="utf-8")
    return path
