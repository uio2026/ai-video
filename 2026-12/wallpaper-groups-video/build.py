"""Build The Seventeen: python build.py [step ...]

Steps, in order: assets, voice, manim, sound, picture, covers, srt, export, verify.
With no step named, all of them run. Downloads and speech are reused, and a
step whose inputs have not changed since it last ran (build/stamps.json) is
skipped; `python build.py --force picture` runs it anyway.
"""

import hashlib
import json
import os
import subprocess as sp
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
os.chdir(HERE)
os.environ["PYTHONUTF8"] = "1"
NAME = "out/The-Seventeen"
TITLE = "The Seventeen: The Wallpaper Groups"
STAMPS = Path("build/stamps.json")

PICTURE_CODE = ["film.py", "shots.py", "subtitles.py", "patterns.py", "motifs.py", "groups.py", "style.py",
                "script.py", "timeline.py", "fonts.py", "assets.json"]
# what each skippable step reads (files or globs) and what it writes
DEPENDS = {
    "manim": (["render_manim.py", "manim_scenes/*.py", "style.py", "groups.py", "fonts.py", "build/timeline.json"],
              ["build/shots/*.mov"]),
    "sound": (["score.py", "voice.py", "script.py", "timeline.py", "build/timeline.json", "build/durations.json"],
              ["out/mix.wav", "build/voice_raw.wav"]),
    "picture": (PICTURE_CODE + ["build/timeline.json", "build/shots/*.mov", "build/assets/*"], ["build/picture.mp4"]),
    "covers": (["film.py", "shots.py", "patterns.py", "motifs.py", "groups.py", "style.py", "fonts.py"],
               ["out/cover.jpg", "out/cover-vertical.jpg"]),
    "export": (["build.py", "build/picture.mp4", "out/mix.wav"], [NAME + ".mp4", NAME + "_compressed.mp4"]),
}
STEPS = ["assets", "voice", "manim", "sound", "picture", "covers", "srt", "export", "verify"]


def py(*args):
    print("  python", *args, flush=True)
    sp.run([sys.executable, *args], check=True)


def files(patterns):
    out = []
    for p in patterns:
        out += sorted(Path().glob(p)) if any(c in p for c in "*?[") else [Path(p)]
    return out


def digest(patterns):
    """Content hash of small files; size and mtime of large ones (media)."""
    h = hashlib.sha1()
    for f in files(patterns):
        h.update(str(f).replace("\\", "/").encode())
        if not f.exists():
            h.update(b"missing")
        elif f.stat().st_size < 4_000_000:
            h.update(f.read_bytes())
        else:
            h.update(f"{f.stat().st_size}:{f.stat().st_mtime_ns}".encode())
    return h.hexdigest()


def stamps():
    return json.loads(STAMPS.read_text(encoding="utf8")) if STAMPS.exists() else {}


def fresh(step):
    ins, outs = DEPENDS[step]
    made = files(outs)
    return bool(made) and all(f.exists() for f in made) and stamps().get(step) == digest(ins)


def mark(step):
    s = stamps()
    s[step] = digest(DEPENDS[step][0])
    STAMPS.parent.mkdir(exist_ok=True)
    STAMPS.write_text(json.dumps(s, indent=1), encoding="utf8")


def require_real():
    """The timeline must come from the recorded speech, never from estimates."""
    sp.run([sys.executable, "-c", "import timeline; timeline.require_real()"], check=True)


def assets():
    if sp.run([sys.executable, "assets.py", "--check"]).returncode:
        py("assets.py")  # downloads what is missing, paced for Wikimedia Commons (about one file a minute)
    py("credits.py")


def voice():
    py("voice.py")        # speaks only lines not yet in build/voice
    py("timeline.py")     # measures them and writes build/timeline.json
    py("check_voice.py")  # ASR round trip of every line (cached in build/asr.json); read its report


def manim():
    require_real()
    py("render_manim.py")


def sound():
    require_real()
    py("score.py")


def picture():
    require_real()
    py("film.py")


def covers():
    require_real()
    py("film.py", "covers")


def srt():
    """out/subtitles/seventeen.en.srt, .zh.srt and .en-zh.srt from the same caption times as the burned-in captions."""
    require_real()
    import timeline

    Path("out/subtitles").mkdir(parents=True, exist_ok=True)
    rows = {lang: timeline.captions(lang) for lang in ("en", "zh")}
    rows["en-zh"] = [(a, b, f"{en}\n{zh}") for (a, b, en), (_, _, zh) in zip(rows["en"], rows["zh"])]
    for lang, caps in rows.items():
        text = "".join(f"{n}\n{timeline.stamp(a)} --> {timeline.stamp(b)}\n{t}\n\n" for n, (a, b, t) in enumerate(caps, 1))
        Path(f"out/subtitles/seventeen.{lang}.srt").write_text(text, encoding="utf8", newline="\n")
        print(f"  out/subtitles/seventeen.{lang}.srt: {len(caps)} captions", flush=True)


def export():
    """The master keeps the rendered picture as it is; the compressed copy is encoded from the master
    exactly as docs/production/export-and-covers.md#compressed-copy gives it (-tune animation: flat colour)."""
    require_real()
    sp.run(["ffmpeg", "-v", "error", "-y", "-i", "build/picture.mp4", "-i", "out/mix.wav", "-map", "0:v", "-map", "1:a",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-metadata", f"title={TITLE}",
            "-metadata", "artist=Uio and Claude", "-metadata:s:a:0", "language=eng", "-movflags", "+faststart",
            f"{NAME}.mp4"], check=True)
    sp.run(["ffmpeg", "-v", "error", "-y", "-i", f"{NAME}.mp4", "-map", "0:v", "-map", "0:a", "-c:v", "libx264",
            "-preset", "slow", "-crf", "20", "-tune", "animation", "-profile:v", "high", "-pix_fmt", "yuv420p",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-x264-params", "keyint=300",
            "-c:a", "copy", "-movflags", "+faststart", f"{NAME}_compressed.mp4"], check=True)


def verify():
    py("verify.py")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    force = "--force" in sys.argv
    unknown = [a for a in args if a not in STEPS]
    if unknown:
        sys.exit(f"unknown step {unknown}; steps: {', '.join(STEPS)}")
    for step in args or STEPS:
        if step in DEPENDS and not force and fresh(step):
            print("==", step, "(up to date)", flush=True)
            continue
        print("==", step, flush=True)
        globals()[step]()
        if step in DEPENDS:
            mark(step)


if __name__ == "__main__":
    main()
