#!/usr/bin/env python3
"""Build an animatic (a timed slideshow with camera moves, voices and subtitles).

Each shot = its image (or a placeholder card if you haven't made it yet), shown
for its duration with a slow zoom or pan, plus scratch voices and subtitles.
Use it to judge the look and pacing of an episode before paying for AI video.

Needs: Python 3 and ffmpeg (Mac: `brew install ffmpeg`).
Scratch voices use the Mac's built-in `say` command if available.

Usage (from this folder):
  python3 make_animatic.py ep01                 # English, all shots
  python3 make_animatic.py ep01 --lang hi       # Hindi
  python3 make_animatic.py ep01 --only A        # only shots starting with A (quick test)
  python3 make_animatic.py ep01 --no-voice      # skip scratch voices
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

W, H, FPS = 1920, 1080, 24
FEMALE = {"AAJI", "SYSTEM", "WHITE SAREE WOMAN", "DEVIKA", "TARA"}
CHILD = {"CHINTU"}
VOICE_PREFS = {
    "en_m": ["Rishi", "Daniel", "Alex", "Fred"],
    "en_f": ["Veena", "Isha", "Samantha", "Karen"],
    "hi_m": ["Lekha"],   # macOS ships one Hindi voice; fine for scratch audio
    "hi_f": ["Lekha"],
}
FONT_FILES = ["/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
              "/System/Library/Fonts/Supplemental/Arial.ttf",
              "/Library/Fonts/Arial Unicode.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
SUB_FONTS = {"en": "Arial", "hi": "Kohinoor Devanagari"}


def run(cmd):
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if r.returncode != 0:
        sys.exit(f"Command failed:\n{' '.join(map(str, cmd))}\n{r.stderr[-2000:]}")
    return r.stdout


def duration(path):
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
               "-of", "default=nw=1:nk=1", str(path)])
    return float(out.strip() or 0)


def pick_voices():
    if not shutil.which("say"):
        return None
    listing = run(["say", "-v", "?"])
    have = {ln.split()[0] for ln in listing.splitlines() if ln.strip()}
    chosen = {}
    for key, prefs in VOICE_PREFS.items():
        chosen[key] = next((v for v in prefs if v in have), None)
    return chosen


def font_file():
    return next((f for f in FONT_FILES if Path(f).exists()), None)


def plain(text):
    return re.sub(r"[*_]", "", text).replace("—", ", ").replace("…", "... ")


def srt_time(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def motion_filter(shot, index, frames):
    """Slow Ken Burns move chosen from the shot's motion notes, else cycled."""
    m = (shot.get("motion", "") + " " + shot.get("type", "")).lower()
    if "push-in" in m or "push in" in m or "ecu" in m:
        kind = "in"
    elif "pull" in m:
        kind = "out"
    elif "pan" in m or "crane" in m:
        kind = "right" if index % 2 else "left"
    else:
        kind = ["in", "right", "out", "left"][index % 4]
    n = max(frames - 1, 1)
    if kind == "in":
        z, x, y = f"1+0.10*on/{n}", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    elif kind == "out":
        z, x, y = f"1.10-0.10*on/{n}", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    elif kind == "right":
        z, x, y = "1.10", f"(iw-iw/zoom)*on/{n}", "ih/2-(ih/zoom/2)"
    else:
        z, x, y = "1.10", f"(iw-iw/zoom)*(1-on/{n})", "ih/2-(ih/zoom/2)"
    sw, sh_ = int(W * 1.25) // 2 * 2, int(H * 1.25) // 2 * 2  # enough headroom for a 10% move
    return (f"scale={sw}:{sh_}:force_original_aspect_ratio=increase,crop={sw}:{sh_},"
            f"zoompan=z='{z}':x='{x}':y='{y}':d=1:s={W}x{H}:fps={FPS}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode", help="episode folder, e.g. ep01")
    ap.add_argument("--lang", choices=["en", "hi"], default="en")
    ap.add_argument("--only", default="", help="comma-separated shot IDs or prefixes, e.g. A or B25,B26")
    ap.add_argument("--no-voice", action="store_true")
    args = ap.parse_args()

    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg not found. On Mac: brew install ffmpeg")
    ep = Path(__file__).resolve().parent / args.episode
    shots = json.loads((ep / "shots.json").read_text(encoding="utf-8"))
    if args.only:
        keys = [k.strip() for k in args.only.split(",") if k.strip()]
        shots = [s for s in shots if any(s["id"] == k or s["id"].startswith(k) for k in keys)]
    images = ep / "images"
    build = ep / "build" / args.lang
    build.mkdir(parents=True, exist_ok=True)
    out_dir = ep / "out"
    out_dir.mkdir(exist_ok=True)

    voices = None if args.no_voice else pick_voices()
    if not args.no_voice and not voices:
        print("Note: no `say` command found, so the animatic will have no scratch voices.")
    font = font_file()

    concat, subs, report = [], [], []
    t0, last_image, missing = 0.0, None, []
    for i, sh in enumerate(shots):
        sid = sh["id"]
        # 1. Scratch voice for each line.
        clips = []
        for k, ln in enumerate(sh["lines"]):
            text = plain(ln[args.lang])
            if voices:
                spk = ln["speaker"].split("(")[0].strip()
                sex = "f" if spk in FEMALE or spk in CHILD else "m"
                voice = voices.get(f"{args.lang}_{sex}")
                aiff = build / f"{sid}_{k}.aiff"
                cmd = ["say", "-o", str(aiff)]
                if voice:
                    cmd[1:1] = ["-v", voice]
                if spk in CHILD:
                    cmd[1:1] = ["-r", "200"]
                run(cmd + [text])
                d = duration(aiff)
            else:
                aiff, d = None, max(1.2, len(text) / 15.0)  # reading-speed estimate
            clips.append((aiff, d, text, ln["speaker"]))

        # 2. Timing: lines start at 0.3s with 0.25s gaps; extend the shot if they overrun.
        need = 0.3 + sum(d + 0.25 for _, d, _, _ in clips) + 0.2 if clips else 0
        dur = max(float(sh["dur"]), need)
        if need > sh["dur"] + 0.05:
            report.append(f"{sid}: planned {sh['dur']}s, dialogue needs {need:.1f}s")
        cursor = 0.3
        for aiff, d, text, spk in clips:
            subs.append((t0 + cursor, t0 + cursor + d, f"{spk.title()}: {text}"))
            cursor += d + 0.25
        starts, c = [], 0.3
        for _, d, _, _ in clips:
            starts.append(c)
            c += d + 0.25

        # 3. Picture: the shot's image, the previous image (panel-only shots), or a placeholder card.
        img = next((images / f"{sid}{ext}" for ext in (".png", ".jpg", ".jpeg", ".webp")
                    if (images / f"{sid}{ext}").exists()), None)
        if img is None and not sh["prompt"] and last_image and sid != "C4":
            img = last_image
        if img is None:
            missing.append(sid)
            card = build / f"{sid}_card.png"
            txt = build / f"{sid}_card.txt"
            desc = sh.get("desc") or "(black / title card)"
            txt.write_text(f"{sid}  ·  {sh['dur']}s  ·  {sh['type']}\n\n" +
                           "\n".join(textwrap.wrap(desc[:300], 60)), encoding="utf-8")
            draw = f"drawtext=textfile='{txt}':fontcolor=white:fontsize=34:line_spacing=14:x=120:y=(h-text_h)/2"
            if font:
                draw += f":fontfile='{font}'"
            bg = "black" if sid == "C4" else "0x1d2230"
            run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=c={bg}:s={W}x{H}",
                 "-vf", draw, "-frames:v", "1", str(card)])
            img = card
        else:
            last_image = img

        frames = int(round(dur * FPS))
        vf = motion_filter(sh, i, frames)
        if sh.get("panel"):
            ptxt = build / f"{sid}_panel.txt"
            panel = sh["panel"].strip()
            if " / " in panel and "\n" not in panel:  # "ENGLISH / हिंदी" -> one language per version
                en_part, hi_part = panel.split(" / ", 1)
                panel = hi_part if args.lang == "hi" else en_part
            ptxt.write_text(panel, encoding="utf-8")
            pdraw = (f"drawtext=textfile='{ptxt}':fontcolor=0xFFD27A:fontsize=40:line_spacing=10:"
                     f"box=1:boxcolor=0x2a1a00@0.72:boxborderw=36:x=(w-text_w)/2:y=(h-text_h)/2-60")
            if font:
                pdraw += f":fontfile='{font}'"
            vf += "," + pdraw
        vf += ",format=yuv420p"

        # 4. Audio: mix the voice clips at their start times, padded with silence.
        cmd = ["ffmpeg", "-y", "-v", "error", "-loop", "1", "-framerate", str(FPS),
               "-t", f"{dur:.3f}", "-i", str(img)]  # -t stops the looped image (otherwise it can hang)
        voiced = [(a, s) for (a, _, _, _), s in zip(clips, starts) if a]
        for a, _ in voiced:
            cmd += ["-i", str(a)]
        cmd += ["-f", "lavfi", "-t", f"{dur:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
        fc = [f"[0:v]{vf}[v]"]
        mix = []
        for k, (_, s) in enumerate(voiced):
            ms = int(s * 1000)
            fc.append(f"[{k+1}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[a{k}]")
            mix.append(f"[a{k}]")
        mix.append(f"[{len(voiced)+1}:a]")
        fc.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=longest,"
                  f"atrim=0:{dur:.3f}[a]")
        clip = build / f"{i:03d}_{sid}.mp4"
        cmd += ["-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
                "-frames:v", str(frames), "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
                "-c:a", "aac", "-b:a", "160k", "-ar", "48000", str(clip)]
        run(cmd)
        concat.append(clip)
        t0 += frames / FPS
        print(f"  {sid:5s} {dur:5.1f}s {'(placeholder)' if sid in missing else ''}")

    # 5. Join the shots, then burn in subtitles.
    lst = build / "concat.txt"
    lst.write_text("".join(f"file '{c.resolve()}'\n" for c in concat), encoding="utf-8")
    joined = build / "joined.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(joined)])
    srt = out_dir / f"{args.episode}_{args.lang}.srt"
    srt.write_text("".join(f"{n+1}\n{srt_time(a)} --> {srt_time(b)}\n{txt}\n\n"
                           for n, (a, b, txt) in enumerate(subs)), encoding="utf-8")
    suffix = f"_{args.only.replace(',', '-')}" if args.only else ""
    final = out_dir / f"{args.episode}_animatic_{args.lang}{suffix}.mp4"
    style = f"FontName={SUB_FONTS[args.lang]},FontSize=20,Outline=2,Shadow=1,MarginV=40"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(joined),
         "-vf", f"subtitles='{srt}':force_style='{style}'", "-c:v", "libx264", "-preset", "veryfast",
         "-crf", "22", "-c:a", "copy", str(final)])

    total = duration(final)
    print(f"\nDone: {final}\nLength: {int(total // 60)}:{int(total % 60):02d}"
          f" · {len(shots)} shots · {len(missing)} placeholders")
    if report:
        print("\nShots where the dialogue is longer than planned (extended automatically):")
        print("\n".join("  " + r for r in report))


if __name__ == "__main__":
    main()
