"""Diktor ovozi: Edge TTS (bepul) + har so'z vaqti. Tinish belgilari ssenariydan tiklanadi.

Chiqish: build/<slug>/narration.wav (-16 LUFS, keyin miksda yakuniy normalizatsiya) + timeline.json
timeline: {"duration", "sections":[{"id","start","end","words":[{"w","s","e"}]}]}
"""
import asyncio, json, re, shutil, wave
from pathlib import Path
from common import ff, BUILD

TICK = 1e-7
SR = 44100
VOICE_FX = ("highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=90:makeup=2,"
            "equalizer=f=180:t=q:w=1:g=1.5,equalizer=f=3200:t=q:w=1.2:g=2")


async def _speak(text, mp3, voice, rate, pitch):
    import edge_tts
    last = None
    for attempt in range(5):
        words, buf = [], bytearray()
        try:
            com = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary="WordBoundary")
            async for ch in com.stream():
                if ch["type"] == "audio":
                    buf += ch["data"]
                elif ch["type"] == "WordBoundary":
                    words.append({"w": ch["text"], "s": ch["offset"] * TICK, "e": (ch["offset"] + ch["duration"]) * TICK})
            if buf:
                Path(mp3).write_bytes(bytes(buf))
                return words
        except Exception as e:  # tarmoq uzilishi — qayta urinish
            last = e
        await asyncio.sleep(3 + attempt * 4)
    raise RuntimeError(f"Edge TTS ishlamadi: {last}")


def restore_punct(words, text):
    """Edge TTS so'zlari tinish belgilarisiz keladi — ssenariy tokenlariga moslab tiklaymiz."""
    toks = text.split()
    norm = lambda s: re.sub(r"[^\w']", "", s.lower())
    j = 0
    for w in words:
        k = j
        while k < len(toks) and norm(toks[k]) != norm(w["w"]) and k < j + 4:
            k += 1
        if k < len(toks) and norm(toks[k]) == norm(w["w"]):
            w["w"] = toks[k]
            j = k + 1
    return words


def wav_dur(p):
    with wave.open(str(p)) as f:
        return f.getnframes() / f.getframerate()


def narrate(ep):
    out = BUILD / ep["slug"]
    out.mkdir(parents=True, exist_ok=True)
    tl_path = out / "timeline.json"
    if tl_path.exists() and (out / "narration.wav").exists():
        return json.loads(tl_path.read_text())
    tmp = out / "tts"
    tmp.mkdir(exist_ok=True)
    voice = ep.get("voice", "en-US-AndrewMultilingualNeural")
    rate, pitch = ep.get("rate", "+6%" if ep["format"] == "short" else "+0%"), ep.get("pitch", "-2Hz")
    gap = ep.get("pause", 0.25 if ep["format"] == "short" else 0.6)
    lead = 0.15                                           # birinchi so'z deyarli darhol — hook kechikmasin
    t, parts, secs = lead, [], []
    sil = tmp / "lead.wav"
    ff("-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", lead, sil)
    parts.append(sil)
    for i, s in enumerate(ep["sections"]):
        mp3, w = tmp / f"{i}.mp3", tmp / f"{i}.wav"
        words = asyncio.run(_speak(s["text"], mp3, voice, rate, pitch))
        ff("-i", mp3, "-af", f"silenceremove=start_periods=1:start_threshold=-50dB,{VOICE_FX}", "-ar", SR, "-ac", 1, w)
        d = wav_dur(w)
        off = words[0]["s"] if words else 0           # boshidagi jimlik kesilgani uchun siljitamiz
        ws = [{"w": x["w"], "s": round(t + max(0, x["s"] - off), 3), "e": round(t + max(0, x["e"] - off), 3)} for x in words]
        secs.append({"id": s.get("id", str(i)), "start": round(t, 3), "end": round(t + d, 3),
                     "words": restore_punct(ws, s["text"])})
        parts.append(w)
        p = s.get("pause", gap)
        pw = tmp / f"{i}_p.wav"
        ff("-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", p, pw)
        parts.append(pw)
        t += d + p
    lst = tmp / "list.txt"
    lst.write_text("".join(f"file '{p.resolve()}'\n" for p in parts))
    ff("-f", "concat", "-safe", 0, "-i", lst, "-af", "loudnorm=I=-16:TP=-1.5:LRA=7", "-ar", SR, "-ac", 1, out / "narration.wav")
    tl = {"duration": round(t, 3), "voice": voice, "sections": secs}
    tl_path.write_text(json.dumps(tl, indent=1, ensure_ascii=False))
    shutil.rmtree(tmp, ignore_errors=True)
    return tl


if __name__ == "__main__":
    import sys
    from common import load_episode
    print(json.dumps(narrate(load_episode(sys.argv[1]))["duration"]))
