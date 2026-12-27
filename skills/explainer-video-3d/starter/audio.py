#!/usr/bin/env python3
"""Voice, timing, effects and mix. film.json is the only place times are written by hand.

  python3 audio.py draft          estimated word times, no voice, no credits: build pictures against this
  python3 audio.py voice [L2 ..]  record missing lines in ElevenLabs (name lines to record them again)
  python3 audio.py align L2 FILE  use your own recording or a sung line: finds its word times (spends credits)
  python3 audio.py sfx            make the effects listed in sfx_make (skips files that exist)
  python3 audio.py timeline       rebuild timeline.json after changing film.json
  python3 audio.py mix            audio/mix.wav at -14 LUFS (audio/music.* is used if it is there)

Needs: ffmpeg, pip install numpy. voice, align and sfx need ELEVENLABS_API_KEY in the environment, and spend credits.
"""
import base64, glob, json, os, re, shutil, subprocess, sys, urllib.error, urllib.request
import numpy as np

R = 48000
API = os.environ.get("ELEVENLABS_API_URL", "https://api.elevenlabs.io/v1")
film = json.load(open("film.json"))
LINES = film["lines"]
os.makedirs("audio", exist_ok=True)


def die(msg):
    sys.exit("ERROR: " + msg)


def spoken(text):
    """What the voice reads: *key words* lose their stars, [tags] stay for the model."""
    return text.replace("*", "")


def shown(text):
    """What the viewer reads: no [tags]."""
    return re.sub(r"\s+", " ", re.sub(r"\[[^\]]*\]", "", text)).strip()


def key(word):
    return re.sub(r"[^\w']", "", word.lower())


def post(path, body, kind="application/json"):
    k = os.environ.get("ELEVENLABS_API_KEY") or die("set ELEVENLABS_API_KEY first")
    q = urllib.request.Request(API + path, body if isinstance(body, bytes) else json.dumps(body).encode(), {"xi-api-key": k, "Content-Type": kind})
    try:
        return urllib.request.urlopen(q, timeout=180).read()
    except urllib.error.HTTPError as e:            # never retried here: a second call is charged again
        die(f"ElevenLabs said {e.code}: {e.read().decode(errors='replace')[:400]}")


def save_audio(path, data):
    """Paid audio is written whole or not at all, so an empty reply can't pass as a recording."""
    if len(data) < 1000:
        die(f"ElevenLabs sent back no usable audio for {path} ({len(data)} bytes). Nothing was saved")
    open(path + ".part", "wb").write(data); os.replace(path + ".part", path)


def set_aside(line):
    """An earlier take cost money: it moves to audio/old, it is never overwritten."""
    for f in sorted(glob.glob(f"audio/{line}.*")):
        os.makedirs("audio/old", exist_ok=True)
        shutil.move(f, f"audio/old/{len(os.listdir('audio/old')):03d}_{os.path.basename(f)}")


def words_from_alignment(al):
    """Character times to word times, leaving out anything inside [tags]."""
    out, cur, inside = [], None, False
    for c, a, b in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if c == "[":
            inside = True
        if inside or c.isspace():
            if cur:
                out.append(cur)
            cur = None
            if c == "]":
                inside = False
            continue
        cur = [cur[0] + c, cur[1], b] if cur else [c, a, b]
    return out + ([cur] if cur else [])


def record(only):
    v = film["voice"]
    v["voice_id"] or die("film.json: voice.voice_id is empty. Take it from your ElevenLabs voice list")
    unknown = set(only) - {l["id"] for l in LINES}
    if unknown:
        die(f"no such line: {', '.join(sorted(unknown))}")
    for l in LINES:
        base = f"audio/{l['id']}"
        old = json.load(open(base + ".json")) if os.path.exists(base + ".json") else None
        if old and l["id"] not in only:
            if old["text"] != spoken(l["text"]):
                print(f"{l['id']}: the text changed since it was recorded. Run: audio.py voice {l['id']}")
            continue
        r = json.loads(post(f"/text-to-speech/{v['voice_id']}/with-timestamps?output_format=mp3_44100_128",
                            {"text": spoken(l["text"]), "model_id": v["model_id"],
                             "voice_settings": {"stability": v["stability"], "similarity_boost": v["similarity_boost"]}}))
        set_aside(l["id"])
        save_audio(base + ".mp3", base64.b64decode(r["audio_base64"]))
        json.dump({"text": spoken(l["text"]), "voice": v, "words": words_from_alignment(r["alignment"])}, open(base + ".json", "w"), indent=1)
        print("recorded", l["id"])


def align(line, src):
    """A recording made elsewhere, spoken or sung, plus its text: find when each word happens."""
    l = next((l for l in LINES if l["id"] == line), None) or die(f"no such line: {line}")
    os.path.isfile(src) or die(f"no such file: {src}")
    ext = os.path.splitext(src)[1].lower()
    ext in (".wav", ".mp3", ".m4a") or die("use a .wav, .mp3 or .m4a file")
    text, mark, nl = shown(spoken(l["text"])), "film" + os.urandom(12).hex(), "\r\n"
    head = f'--{mark}{nl}Content-Disposition: form-data; name="text"{nl}{nl}{text}{nl}--{mark}{nl}Content-Disposition: form-data; name="file"; filename="line{ext}"{nl}Content-Type: application/octet-stream{nl}{nl}'
    r = json.loads(post("/forced-alignment", head.encode() + open(src, "rb").read() + f"{nl}--{mark}--{nl}".encode(), f"multipart/form-data; boundary={mark}"))
    c = r["characters"]
    words = words_from_alignment({"characters": [x["text"] for x in c], "character_start_times_seconds": [x["start"] for x in c], "character_end_times_seconds": [x["end"] for x in c]})
    if os.path.abspath(src) != os.path.abspath(f"audio/{line}{ext}"):
        set_aside(line)
        shutil.copy(src, f"audio/{line}{ext}")
    json.dump({"text": spoken(l["text"]), "voice": "own recording", "words": words}, open(f"audio/{line}.json", "w"), indent=1)
    print(f"{line}: {len(words)} words timed, fit {r.get('loss', 0):.2f} (lower is better)")


def draft_words(l, wps=2.4):
    t, out = 0.0, []
    for w in shown(spoken(l["text"])).split():
        d = (len(key(w)) + 2) / 6.2 / wps
        out.append([w, t, t + d * .92])
        t += d + (.25 if w[-1] in ".?!:;" else .12 if w[-1] == "," else 0)
    return out


def timeline(draft=False):
    """One timing table for picture, subtitles and sound."""
    words, subs, problems = [], [], []
    for n, l in enumerate(LINES):
        f = f"audio/{l['id']}.json"
        real = os.path.exists(f) and not draft
        ws = json.load(open(f))["words"] if real else draft_words(l)
        at, end = l["at"], l["at"] + ws[-1][2]
        if "max" in l and ws[-1][2] > l["max"]:
            problems.append(f"{l['id']} runs {ws[-1][2]:.2f} s, {ws[-1][2] - l['max']:.2f} s over its window: shorten the copy or move the next line")
        if n + 1 < len(LINES) and end > LINES[n + 1]["at"]:
            problems.append(f"{l['id']} overlaps {LINES[n + 1]['id']} by {end - LINES[n + 1]['at']:.2f} s")
        if end > film["duration"]:
            problems.append(f"{l['id']} ends after the film does")
        # carry the *key word* marks from the script onto the timed words
        marks, on = [], False
        for w in shown(l["text"]).split():
            starts = w.startswith("*"); on = on or starts
            marks.append(on)
            if "*" in w[1 if starts else 0:]:
                on = False
        if len(marks) != len(ws):
            die(f"{l['id']}: {len(ws)} timed words but {len(marks)} in the script. Record it again: audio.py voice {l['id']}")
        words += [{"line": l["id"], "word": w, "start": round(at + a, 3), "end": round(at + b, 3)} for w, a, b in ws]
        # subtitles: short groups, broken at punctuation, about 5 words or 26 characters
        group = []
        for i, (w, a, b) in enumerate(ws):
            group.append(i)
            text = " ".join(ws[j][0] for j in group)
            nxt = ws[i + 1][0] if i + 1 < len(ws) else ""
            last = nxt and nxt[-1] in ".,?!:;" and len(text + nxt) <= 30    # don't strand the last word of a phrase
            if not nxt or w[-1] in ".,?!:;" or (not last and (len(group) >= 5 or len(text + nxt) > 26)):
                t = " ".join(f"*{ws[j][0]}*" if marks[j] else ws[j][0] for j in group).replace("* *", " ")
                stop = at + ws[i + 1][1] if nxt else min(end + .25, LINES[n + 1]["at"] if n + 1 < len(LINES) else film["duration"])
                subs.append({"start": round(at + ws[group[0]][1] - (.04 if at else 0), 3), "end": round(stop - (.04 if nxt else 0), 3), "text": t})
                group = []
    for a, b in zip(subs, subs[1:]):                 # never two subtitles at once
        a["end"] = min(a["end"], b["start"])
    for s in subs:
        n, d = len(s["text"].replace("*", "")), s["end"] - s["start"]
        if n / d > 20:
            problems.append(f"subtitle at {s['start']:.2f} s is too fast to read: {n / d:.0f} characters a second, 20 at most")
    events = {}
    for name, e in film["events"].items():
        hit = [w for w in words if key(w["word"]) == key(e["cue"]) and e.get("line", w["line"]) == w["line"]] if "cue" in e else None
        if hit == []:
            die(f"event {name}: the word \"{e['cue']}\" is not in the script")
        t0 = (hit[0]["start"] if hit else e["at"]) + e.get("offset", 0)
        events[name] = [round(t0 + i * e.get("every", 0), 3) for i in range(e.get("count", 1))]
    json.dump({"draft": draft, "words": words, "subs": subs, "events": events}, open("timeline.json", "w"), indent=1)
    def clock(t, dot):
        ms = round(t * 1000); return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d}{dot}{ms % 1000:03d}"
    sung = "lyrics" in film.get("captions", {}).values()
    note = (lambda x: f"\u266a {x} \u266a") if sung else (lambda x: x)      # music notes mark sung words in a caption file
    cues = lambda dot: "\n".join(f"{i}\n{clock(s['start'], dot)} --> {clock(s['end'], dot)}\n{note(s['text'].replace('*', ''))}\n" for i, s in enumerate(subs, 1))
    open("audio/subtitles.srt", "w", encoding="utf-8").write(cues(","))
    open("audio/subtitles.vtt", "w", encoding="utf-8").write("WEBVTT\n\n" + cues("."))
    print(f"timeline.json: {len(words)} words, {len(subs)} subtitles, events {events}")
    for p in problems:
        print("CHECK:", p)


def effects():
    for s in film["sfx_make"]:
        out = f"audio/{s['file']}.mp3"
        if os.path.exists(out):
            continue
        save_audio(out, post("/sound-generation", {"text": s["prompt"], "duration_seconds": s["seconds"], "model_id": "eleven_text_to_sound_v3"}))
        print("made", out)


def read(f):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ar", str(R), "-ac", "2", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, "f4").reshape(-1, 2).copy()


def find(name):
    hits = sorted(glob.glob(f"audio/{name}.wav") + glob.glob(f"audio/{name}.mp3") + glob.glob(f"audio/{name}.m4a"), key=os.path.getmtime)
    return hits[-1] if hits else None


def mix():
    T = json.load(open("timeline.json")); N = int(film["duration"] * R)
    vo, fx = np.zeros((N, 2), "f4"), np.zeros((N, 2), "f4")

    def put(bus, x, at):
        i = round(at * R); x = x[max(0, -i):]; i = max(0, i); x = x[:max(0, N - i)]; bus[i:i + len(x)] += x

    for l in LINES:
        f = find(l["id"])
        put(vo, read(f), l["at"]) if f else print("no voice yet for", l["id"])
    talk = np.zeros(N, "f4")
    for w in T["words"]:
        talk[int(w["start"] * R):int(w["end"] * R)] = 1
    rms = lambda x, on: float(np.sqrt((x[on] ** 2).mean() + 1e-12)) if on.any() else 0.0
    voice = rms(vo, talk > 0) if np.abs(vo).max() > 0 else 0.1
    fxdone = 0
    for s in film["sfx"]:
        f = find(s["file"])
        if not f:
            print("missing effect:", s["file"]); continue
        x = read(f); x = x / (np.abs(x).max() + 1e-9) * 10 ** (s["db"] / 20); peak = np.abs(x).max(1).argmax() / R
        for i, at in enumerate(T["events"][s["event"]] if "event" in s else [s["at"]]):
            put(fx, x * (1 - .08 * (i % 3)), at - peak)   # the loudest moment lands on the picture
            fxdone += 1
    out = vo + fx
    f = find("music")
    if f:
        x = read(f)[int(film.get("music_start", 0) * R):][:N]
        if len(x) < N:
            print(f"CHECK: the music is {(N - len(x)) / R:.1f} s shorter than the film")
        m = np.zeros((N, 2), "f4"); m[:len(x)] = x
        # one steady level under the whole film: no ducking, no planned dips
        m *= 10 ** (film.get("music_db", -7) / 20) * voice / (rms(m, np.abs(m).max(1) > 1e-4) + 1e-9)
        fade = min(N, int(1.5 * R)); m[-fade:] *= np.linspace(1, 0, fade)[:, None]
        db = lambda a: 20 * np.log10(a + 1e-9)
        print(f"voice {db(rms(vo, talk > 0)):.1f} dB, music under it {db(rms(m, talk > 0)):.1f} dB")
        out = out + m
    else:
        print("no audio/music.* yet: mixing voice and effects only")
    if not np.abs(out).max():
        out[:] = 0; subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(R), "-ac", "2", "-i", "-", "audio/mix.wav"], input=out.tobytes(), check=True)
        print("audio/mix.wav is silent: nothing recorded yet"); return
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(R), "-ac", "2", "-i", "-", "-c:a", "pcm_f32le", "audio/mix_pre.wav"], input=out.astype("f4").tobytes(), check=True)
    target = "loudnorm=I=-14:TP=-1.5:LRA=11"
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", "audio/mix_pre.wav", "-af", target + ":print_format=json", "-f", "null", "-"], capture_output=True, text=True, check=True).stderr
    j = json.loads(log[log.rindex("{"):log.rindex("}") + 1])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "audio/mix_pre.wav", "-af", f"{target}:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true", "-ar", str(R), "-c:a", "pcm_s24le", "audio/mix.wav"], check=True)
    print(f"audio/mix.wav: {fxdone} effect hits, was {j['input_i']} LUFS, now about -14")


if __name__ == "__main__":
    cmd, args = (sys.argv[1] if len(sys.argv) > 1 else ""), sys.argv[2:]
    if cmd == "draft": timeline(draft=True)
    elif cmd == "voice": record(args); timeline()
    elif cmd == "align" and len(args) == 2: align(*args); timeline()
    elif cmd == "sfx": effects()
    elif cmd == "timeline": timeline()
    elif cmd == "mix": mix()
    else: sys.exit(__doc__)
