"""YouTube/Instagram uchun tayyor matnlar (meta.md) — qo'lda yuklashda ko'chirib qo'yiladi."""


def write(ep, tl, shots, path):
    m = ep.get("meta", {})
    short = ep["format"] == "short"
    credits = sorted({s["credit"] for s in shots if s.get("credit")} | set(m.get("credits", [])))
    L = [f"# {ep['slug']}", ""]
    L += ["## YouTube sarlavha variantlari (≤100 belgi)"] + [f"{i+1}. {t}" for i, t in enumerate(m.get("titles", [m.get("title", "")]))]
    desc = m.get("description", "")
    if not short:
        ch = [f"{int(s['start']//60)}:{int(s['start']%60):02d} {src.get('chapter', s['id'])}"
              for s, src in zip(tl["sections"], ep["sections"]) if src.get("chapter") or s is tl["sections"][0]]
        if ch and not ch[0].startswith("0:00"):
            ch[0] = "0:00 " + ch[0].split(" ", 1)[1]
        desc += "\n\nChapters:\n" + "\n".join(ch)
    if m.get("sources"):
        desc += "\n\nSources:\n" + "\n".join(f"• {u}" for u in m["sources"])
    if credits:
        desc += "\n\nFootage & images: " + "; ".join(credits) + (". Licensed under CC BY 4.0 where noted." if any(
            c.startswith(("ESA", "ESO")) for c in credits) else "")
    desc += "\nMusic & sound design: Veritas Cosmica (original)."
    L += ["", "## Tavsif", desc.strip(), "", "## Teglar", ", ".join(m.get("tags", [])), "",
          "## Pinned comment", m.get("pinned_comment", ""), "",
          "## Instagram / Reels matni", m.get("instagram", ""), "",
          "## YouTube sozlamalari",
          f"- Format: {'Shorts (9:16)' if short else 'Uzun video (16:9)'}; rejalashtirilgan sana: {ep.get('publish_on', '-')} {ep.get('slot', '')}",
          "- Altered or synthetic content: " + ("HA (fotorealistik CGI/sintetik kadr bor)" if ep.get("synthetic") else "yo'q (haqiqiy NASA/ESA kadrlari va infografika)"),
          "- Til: English; Kategoriya: Science & Technology"]
    if not short and ep.get("shorts"):
        L += ["", "## Shu videodan Shorts'lar", *[f"- {s}" for s in ep["shorts"]]]
    path.write_text("\n".join(L) + "\n", encoding="utf-8")
