"""Check the finished film. Writes build/verify.log and exits non-zero on any failure.

  python verify.py          full check of out/music-theory-heard.mp4
  python verify.py audio    only the audio checks, on out/mix.wav (quick, before the picture exists)

Checks: stream properties and length; the decoded soundtrack against the mix (sync at every narration line);
the pitch of every note in every example, measured from the decoded audio; that the keys lit on screen at each
note are the notes that sound; black or frozen frames; captions (width, glyph coverage, SRT agreement);
loudness and peak; covers.
"""
import json
import os
import subprocess
import sys

import numpy as np
import pyloudnorm as pyln
from scipy.io import wavfile
from scipy.signal import resample_poly

import pitchcheck as pc

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(HERE, "build")
OUT = os.path.join(HERE, "out")
FILM = os.path.join(OUT, "subtitles", "music-theory-heard.mp4")
SR = 48000
LOG = []
FAIL = []


def log(msg):
    print(msg)
    LOG.append(msg)


def check(ok, msg):
    log(("PASS  " if ok else "FAIL  ") + msg)
    if not ok:
        FAIL.append(msg)


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path],
                         capture_output=True, check=True).stdout
    return json.loads(out.decode("utf-8"))


def decode_audio(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "2", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).reshape(-1, 2).astype(np.float32) / 32768.0


def audio_checks(x, tl, notes, label):
    # loudness and peak
    meter = pyln.Meter(SR)
    lufs = meter.integrated_loudness(x.astype(np.float64))
    up = resample_poly(x, 4, 1, axis=0)
    tp = 20 * np.log10(np.abs(up).max() + 1e-12)
    check(-17.0 <= lufs <= -15.0, f"{label}: integrated loudness {lufs:.1f} LUFS (target -16)")
    check(tp <= -0.5, f"{label}: true peak {tp:.2f} dBTP")
    # every narration line is present where the clock says it is
    missing = []
    for ln in tl["lines"]:
        i0 = int(ln["t"] * SR)
        i1 = int((ln["t"] + min(ln["dur"], 1.5)) * SR)
        seg = x[i0:i1].mean(1)
        if np.sqrt((seg ** 2).mean()) < 0.01:
            missing.append(ln["text"][:40])
    check(not missing, f"{label}: narration present at all {len(tl['lines'])} lines" + (f" (silent: {missing[:3]})" if missing else ""))
    # pitch of every note
    res = pc.check_notes(x, SR, notes)
    bad = [r for r in res if not r["ok"]]
    devs = np.array([abs(r["dev"]) for r in res if r["dev"] is not None])
    by_ins = {}
    for r in res:
        by_ins.setdefault(r["ins"], []).append(abs(r["dev"]) if r["dev"] is not None else 99)
    summary = ", ".join(f"{k} {len(v)} (max {max(v):.1f}c)" for k, v in sorted(by_ins.items()))
    check(not bad, f"{label}: pitch of {len(res)} notes within tolerance; median {np.median(devs):.2f} cents, "
                   f"95th percentile {np.percentile(devs, 95):.2f}; {summary}")
    for r in bad[:20]:
        log(f"      off: {r}")
    ch = pc.check_chords(x, SR, notes)
    badc = [r for r in ch if not r["ok"]]
    check(not badc, f"{label}: {len(ch)} piano chords, the loudest pitch classes are the chord's own notes")
    for r in badc[:10]:
        log(f"      chord: {r}")
    return res


def caption_checks(tl):
    from fontTools.ttLib import TTFont
    import stage
    en_cmap = TTFont(os.path.join(B, "fonts", "Inter.ttf")).getBestCmap()
    zh_cmap = TTFont(os.path.join(B, "fonts", "NotoSansSC.ttf")).getBestCmap()
    miss = set()
    wide = []
    for c in tl["cues"]:
        for ch in c["en"]:
            if ord(ch) not in en_cmap:
                miss.add(ch)
        for ch in c["zh"]:
            if ord(ch) not in zh_cmap:
                miss.add(ch)
        fe, fz = stage.caption_fonts(c["en"], c["zh"])
        we, wz = fe.measureText(c["en"]), fz.measureText(c["zh"])
        if max(we, wz) > stage.CAP_MAX:
            wide.append((c["en"], int(we), int(wz)))
    check(not miss, f"captions: every character has a glyph (Inter for English, Noto Sans SC for Chinese)" +
          (f"; missing {sorted(miss)}" if miss else ""))
    check(not wide, f"captions: all {len(tl['cues'])} cues fit within {stage.CAP_MAX} px on one line per language" +
          (f"; too wide: {wide[:3]}" if wide else ""))
    ts = [(c["t0"], c["t1"]) for c in tl["cues"]]
    check(all(a < b for a, b in ts) and all(ts[i][1] <= ts[i + 1][0] + 1e-6 for i in range(len(ts) - 1)),
          "captions: cue times increase and never overlap")
    # the SRT files say the same as the timeline
    srt = open(os.path.join(OUT, "subtitles", "music-theory-heard.en-zh.srt"), encoding="utf-8").read().strip().split("\n\n")
    check(len(srt) == len(tl["cues"]), f"captions: en-zh SRT has {len(srt)} cues, timeline {len(tl['cues'])}")
    # each caption phrase starts within 0.4 s of its words in the narration
    late = []
    for c in tl["cues"]:
        ln = [l for l in tl["lines"] if l["t"] - 0.01 <= c["t0"] <= l["t"] + l["dur"] + 0.01]
        if not ln:
            late.append(c["en"])
            continue
        ws = [w["t"] for w in ln[0]["words"]]
        if min(abs(w - c["t0"]) for w in ws) > 0.4 and abs(c["t0"] - ln[0]["t"]) > 0.4:
            late.append(c["en"])
    check(not late, "captions: every phrase starts on a spoken word" + (f"; off: {late[:3]}" if late else ""))


def keys_checks(notes):
    """Decode frames at note onsets and test that the keys of the sounding notes are lit (coloured) on screen."""
    import scenes1 as S1
    import scenes2 as S2
    kb_for = {}
    for ex in ("octave_pair", "harmonic_series", "ratio_fifth", "ratio_fourth", "ratio_third", "ode_to_joy",
               "i_iv_v_i",
               "v7_i", "cad_authentic", "cad_plagal", "cad_half", "cad_deceptive", "pop_progression", "ii_v_i_jazz",
               "beethoven5", "phrase_question", "phrase_answer", "sus4", "piece", "open_motif", "finale"):
        kb_for[ex] = S1.KB
    kb_for["chromatic"] = S1.BIG
    for ex in ("triad_c", "chord_major", "chord_minor", "chord_dim", "chord_aug", "diatonic_chords"):
        kb_for[ex] = S2.CHKB
    kb_for["intervals"] = S1.IKB
    for ex in ("c_major_scale", "g_major_scale", "scale_to_seven", "scale_home", "a_minor_scale", "twinkle_major",
               "twinkle_minor", "pentatonic_tune"):
        kb_for[ex] = S1.SKB
    for ex in ("mode_dorian", "mode_phrygian", "mode_lydian", "mode_mixolydian"):
        kb_for[ex] = S2.MKB
    kb_for["fifths_climb"] = S2.CKB
    # sample each piano note 0.12 s after its onset (or at mid-note if it is short)
    probes = []
    for e in notes:
        kb = kb_for.get(e["ex"])
        if kb is None or e.get("m") is None or e["ins"] != "piano" or e["d"] < 0.15:
            continue
        m = int(round(e["m"]))
        if not kb.lo <= m <= kb.hi:
            continue
        probes.append((e["t"] + min(0.12, e["d"] * 0.5), kb, m, e["ex"]))
    times = sorted({round(p[0] * 30) for p in probes})
    log(f"      decoding {len(times)} frames for {len(probes)} key probes")
    frames = {}
    # one sequential pass: decode every frame, keep only the ones probed
    import cv2
    need = set(times)
    cap = cv2.VideoCapture(FILM)
    n = 0
    while need:
        if not cap.grab():
            break
        if n in need:
            ok, fr = cap.retrieve()
            if ok:
                frames[n] = fr[..., ::-1]
            need.discard(n)
        n += 1
    cap.release()
    import film
    import stage
    X_ = film.Ctx()

    def sample(fr, kb, m, t):
        r = kb.rect(m)
        if m % 12 in (1, 3, 6, 8, 10):
            x, y = r.centerX(), r.top() + r.height() * 0.42
            base = np.array(stage.KEY_BLACK)
        else:
            # just below the black keys: always white-key surface, clear of the badges drawn lower on the keys
            x, y = r.centerX(), r.top() + kb.h * kb.bh + 7
            base = np.array(stage.KEY_WHITE)
        x, y = film.to_screen(x, y, film.cam(t, X_))      # where the camera puts that point
        x, y = int(round(x)), int(round(y))
        px = fr[y - 2:y + 3, x - 2:x + 3].reshape(-1, 3).mean(0)
        d = np.abs(px - base).max()
        if m % 12 in (1, 3, 6, 8, 10):
            d = d * 18 / 35          # black keys: the modes chapter tints its window of keys gold; a lit key changes far more
        else:
            d = min(d, np.abs(px - np.array(stage.KEY_DIM)).max())   # white keys greyed out on purpose (pentatonic)
        # a lit key takes on its note's colour: require a change of hue too, so a keyboard that is only fading
        # in or out (a change of brightness) never counts as lit
        hue = np.abs(px / px.sum() - base / base.sum()).max()
        if hue < 0.02:
            d = 0.0
        return d, px

    def sounding(m, t):
        return any(e.get("m") is not None and int(round(e["m"])) == m and e["t"] - 0.4 <= t <= e["t"] + e["d"] + 0.5
                   for e in notes)

    unlit, controls, false_lit = [], 0, []
    for t, kb, m, ex in probes:
        fr = frames.get(round(t * 30))
        if fr is None:
            unlit.append((ex, m, round(t, 2), "no frame"))
            continue
        d, px = sample(fr, kb, m, t)
        if d < 18:
            unlit.append((ex, m, round(t, 2), px.astype(int).tolist()))
        # control: a nearby key that is silent must not look lit
        for m2 in (m + 2, m - 2, m + 3, m - 3):
            if kb.lo <= m2 <= kb.hi and not sounding(m2, t):
                controls += 1
                d2, px2 = sample(fr, kb, m2, t)
                if d2 >= 18:
                    false_lit.append((ex, m2, round(t, 2), px2.astype(int).tolist()))
                break
    check(not unlit, f"picture: the keys of all {len(probes)} sounding piano notes are lit on screen at that moment" +
          (f"; unlit: {unlit[:6]}" if unlit else ""))
    check(len(false_lit) <= 0.02 * controls,
          f"picture: control keys that are silent are not lit ({controls - len(false_lit)} of {controls})" +
          (f"; lit anyway: {false_lit[:6]}" if false_lit else ""))
    from collections import Counter
    if false_lit:
        log(f"      lit-anyway controls by example: {dict(Counter(f[0] for f in false_lit))}")


def frame_checks(total):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", FILM, "-vf", "scale=96:54,format=gray", "-f", "rawvideo", "-"],
                         capture_output=True, check=True).stdout
    v = np.frombuffer(raw, np.uint8).reshape(-1, 54, 96).astype(np.int16)
    n = len(v)
    check(abs(n - round(total * 30)) <= 1, f"picture: {n} frames decoded, expected {round(total * 30)}")
    mean = v.reshape(n, -1).mean(1)
    black = np.where(mean < 6)[0]
    black = black[black > 30]
    check(len(black) == 0, f"picture: no black frames after the first second ({len(black)} found)")
    diff = np.abs(np.diff(v, axis=0)).reshape(n - 1, -1).max(1)
    still = diff == 0
    run, longest, at = 0, 0, 0
    for i, s in enumerate(still):
        run = run + 1 if s else 0
        if run > longest:
            longest, at = run, i
    check(longest / 30 < 12, f"picture: longest stretch without any change {longest / 30:.1f} s (at {at / 30:.0f} s)")
    jumps = np.abs(np.diff(mean))
    check(jumps.max() < 40, f"picture: no flashes; largest frame-to-frame brightness change {jumps.max():.1f}")


def cover_checks():
    from PIL import Image
    for name, size in (("out/cover.jpg", (1920, 1080)), ("out/cover-vertical.jpg", (1080, 1920))):
        p = os.path.join(HERE, name)
        if not os.path.exists(p):
            check(False, f"{name} exists")
            continue
        im = Image.open(p)
        sub = getattr(im, "layer", None)
        from PIL import JpegImagePlugin
        ss = JpegImagePlugin.get_sampling(im)
        check(im.size == size and ss == 0, f"{name}: {im.size[0]}x{im.size[1]}, chroma 4:4:4 ({'yes' if ss == 0 else ss})")


def main():
    audio_only = len(sys.argv) > 1 and sys.argv[1] == "audio"
    tl = json.load(open(os.path.join(B, "timeline.json"), encoding="utf-8"))
    notes = json.load(open(os.path.join(B, "notes.json")))
    log(f"timeline {tl['total']:.2f} s, {len(tl['lines'])} lines, {len(notes)} notes")
    if audio_only:
        sr, x = wavfile.read(os.path.join(OUT, "mix.wav"))
        x = x.astype(np.float32) / 32768.0
        audio_checks(x, tl, notes, "mix.wav")
        caption_checks(tl)
    else:
        info = probe(FILM)
        v = [s for s in info["streams"] if s["codec_type"] == "video"][0]
        a = [s for s in info["streams"] if s["codec_type"] == "audio"][0]
        check(v["width"] == 1920 and v["height"] == 1080, f"video {v['width']}x{v['height']}")
        check(v["codec_name"] == "h264" and v["pix_fmt"] == "yuv420p" and v["r_frame_rate"] == "30/1",
              f"video {v['codec_name']} {v['pix_fmt']} {v['r_frame_rate']} fps")
        check(a["codec_name"] == "aac" and int(a["channels"]) == 2 and int(a["sample_rate"]) == SR,
              f"audio {a['codec_name']} {a['channels']} ch {a['sample_rate']} Hz")
        dur = float(info["format"]["duration"])
        check(abs(dur - tl["total"]) < 0.1, f"duration {dur:.2f} s (timeline {tl['total']:.2f} s)")
        x = decode_audio(FILM)
        sr, mix = wavfile.read(os.path.join(OUT, "mix.wav"))
        mix = mix.astype(np.float32) / 32768.0
        # sync: the soundtrack in the film lines up with the mix at every narration line
        offs = []
        for ln in tl["lines"]:
            i0 = int(ln["t"] * SR)
            a_ = mix[i0:i0 + SR // 2].mean(1)
            b_ = x[i0 - 2400:i0 + SR // 2 + 2400].mean(1)
            if len(a_) < SR // 2 or len(b_) < len(a_) + 4800:
                continue
            cc = np.correlate(b_, a_, "valid")
            offs.append((np.argmax(cc) - 2400) / SR * 1000)
        offs = np.array(offs)
        check(np.abs(offs).max() <= 2.0 and len(offs) == len(tl["lines"]),
              f"sync: film audio matches the mix at {len(offs)} lines, offsets {offs.min():.2f} to {offs.max():.2f} ms")
        audio_checks(x, tl, notes, "film audio")
        caption_checks(tl)
        frame_checks(tl["total"])
        keys_checks(notes)
        cover_checks()
    open(os.path.join(B, "verify.log"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
    print(f"\n{len(FAIL)} failure(s)")
    sys.exit(1 if FAIL else 0)


if __name__ == "__main__":
    main()
