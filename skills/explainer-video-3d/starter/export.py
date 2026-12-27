#!/usr/bin/env python3
"""Join frames and sound into finished files, then check them.

  python3 export.py 9x16 16x9 1x1      make and check these sizes
  python3 export.py --check FILE.mp4   check a finished file only
  python3 export.py --shrink FILE.mp4 [--mb 15] [--h264]
        a smaller copy, compared with the original. --mb fits a size limit, --h264 plays on older devices

Needs: ffmpeg, pip install numpy.
"""
import json, os, re, subprocess, sys
import numpy as np

film = json.load(open("film.json")); FPS = film["fps"]; N = round(film["duration"] * FPS)
# Chrome's JPEGs are full-range BT.601. Without this conversion the film shifts colour slightly.
COLOUR = "scale=in_range=pc:in_color_matrix=bt601:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p"


def make(size):
    d = f"frames/{size}"; missing = [f for f in range(N) if not os.path.exists(f"{d}/{f:05d}.jpg")]
    if missing:
        sys.exit(f"ERROR: {size} is missing {len(missing)} frames, first {missing[0]}. Run capture.mjs film {size} again")
    if not os.path.exists("audio/mix.wav"):
        sys.exit("ERROR: no audio/mix.wav. Run audio.py mix")
    if json.load(open("timeline.json"))["draft"]:
        print("CHECK: this is still on draft timing, not the recorded voice")
    w, h = film["sizes"][size]; os.makedirs("exports", exist_ok=True); out = f"exports/{film['name']}_v{film['version']}_{w}x{h}.mp4"
    if os.path.exists(out):
        sys.exit(f"ERROR: {out} exists. Raise \"version\" in film.json, or move that file away. Exports are never overwritten")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", d + "/%05d.jpg", "-i", "audio/mix.wav", "-frames:v", str(N), "-vf", COLOUR,
                    "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-maxrate", "40M", "-bufsize", "60M", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
                    "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-t", str(film["duration"]), "-movflags", "+faststart", out + ".part.mp4"], check=True)
    os.replace(out + ".part.mp4", out)
    return out


def shrink(src, mb=None, h264=False):
    """A smaller copy that has to prove it still looks like the original."""
    p = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", src], capture_output=True, check=True, text=True).stdout)
    v = next(s for s in p["streams"] if s["codec_type"] == "video"); secs, old = float(p["format"]["duration"]), int(p["format"]["size"])
    sound = 160 if mb else 192; out = f"{os.path.splitext(src)[0]}_{'H264' if h264 else 'HEVC'}{f'_max{mb:g}MB' if mb else '_small'}.mp4"
    if os.path.exists(out): sys.exit(f"ERROR: {out} exists. Move it away first")
    codec = ["-c:v", "libx264", "-preset", "slow"] if h264 else ["-c:v", "libx265", "-preset", "medium", "-tag:v", "hvc1", "-x265-params", "log-level=error"]
    tail = ["-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", f"{sound}k", "-movflags", "+faststart"]
    ff = ["ffmpeg", "-v", "error", "-y", "-i", src]; tmp = out + ".part.mp4"
    if mb:                                            # a size limit needs two passes: the first measures, the second spends
        kbps = int(mb * 1e6 * 8 * .96 / secs / 1000 - sound)
        if kbps < 300: sys.exit(f"ERROR: {mb:g} MB leaves {kbps} kbps for {secs:.0f} s of picture. Raise the limit or shorten the film")
        log = out + ".pass"
        both = lambda n: (["-pass", str(n), "-passlogfile", log] if h264 else ["-x265-params", f"log-level=error:pass={n}:stats={log}"])
        subprocess.run(ff + codec + both(1) + ["-b:v", f"{kbps}k", "-an", "-f", "null", os.devnull], check=True)
        subprocess.run(ff + codec + both(2) + ["-b:v", f"{kbps}k"] + tail + [tmp], check=True)
        for f in os.listdir(os.path.dirname(out) or "."):
            if f.startswith(os.path.basename(log)): os.remove(os.path.join(os.path.dirname(out), f))
    else:
        subprocess.run(ff + codec + ["-crf", "18" if h264 else "20"] + tail + [tmp], check=True)
    os.replace(tmp, out); new = os.path.getsize(out)
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", out, "-i", src, "-lavfi", "[0:v][1:v]ssim", "-f", "null", "-"], capture_output=True, text=True, check=True).stderr
    like = float(re.findall(r"All:([\d.]+)", log)[-1])
    print(f"{out}: {old / 1e6:.1f} MB to {new / 1e6:.1f} MB, {new * 8 / secs / 1e6:.1f} Mbps, similarity {like:.3f}")
    bad = []
    if mb and new > mb * 1e6: bad.append(f"over the {mb:g} MB limit")
    if new >= old: bad.append("not smaller than the original: send the original")
    if like < .98: bad.append("the picture has changed. Compare a dark frame and a fast frame at full size before sending" + (f", or go below {min(v['width'], v['height'])} lines" if mb else ""))
    for b in bad: print("  CHECK:", b)
    return not bad


def check(f, want=None):
    p = json.loads(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-show_streams", "-show_format", "-of", "json", f], capture_output=True, check=True, text=True).stdout)
    v = next(s for s in p["streams"] if s["codec_type"] == "video"); a = [s for s in p["streams"] if s["codec_type"] == "audio"]
    bad = []
    if want and [v["width"], v["height"]] != want: bad.append(f"size is {v['width']}x{v['height']}")
    if int(v["nb_read_packets"]) != N: bad.append(f"{v['nb_read_packets']} frames, expected {N}")
    if not a: bad.append("no sound")
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vf", "scale=96:96", "-pix_fmt", "gray", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout, "u1").reshape(-1, 96 * 96).astype("f4")
    step = np.abs(np.diff(x, axis=0)).mean(1); skip = np.abs(x[2:] - x[:-2]).mean(1)
    for i in np.where((np.minimum(step[:-1], step[1:]) > 6) & (skip < .35 * np.minimum(step[:-1], step[1:])))[0]: bad.append(f"single odd frame at {(i + 1) / FPS:.2f} s")
    dark = np.where(x.max(1) < 12)[0]
    if len(dark): bad.append(f"{len(dark)} black frames, first at {dark[0] / FPS:.2f} s")
    loud = ""
    if a:
        log = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
        I = float(re.findall(r"I:\s+(-?[\d.]+|-inf) LUFS", log)[-1]); pk = float(re.findall(r"Peak:\s+(-?[\d.]+|-inf) dBFS", log)[-1]); loud = f", {I} LUFS, peak {pk} dBTP"
        if not -15 <= I <= -13: bad.append(f"loudness is {I} LUFS, target -14")
        if pk > -1: bad.append(f"peak is {pk} dBTP, target -1.5 or lower")
    sheet = os.path.splitext(f)[0] + "_sheet.jpg"; n = 12
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-vf", f"select='not(mod(n\\,{max(1, len(x) // n)}))',scale=320:-2,tile=6x2", "-frames:v", "1", "-fps_mode", "passthrough", sheet], check=True)
    print(f"{f}: {v['width']}x{v['height']}, {v['nb_read_packets']} frames, {int(p['format']['size']) / 1e6:.1f} MB{loud}\n  look at {sheet}")
    for b in bad: print("  CHECK:", b)
    return not bad


if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    if sys.argv[1] == "--check": sys.exit(0 if check(sys.argv[2]) else 1)
    if sys.argv[1] == "--shrink":
        a = sys.argv[2:]; sys.exit(0 if shrink(a[0], float(a[a.index("--mb") + 1]) if "--mb" in a else None, "--h264" in a) else 1)
    ok = [check(make(s), film["sizes"][s]) for s in sys.argv[1:]]; sys.exit(0 if all(ok) else 1)
