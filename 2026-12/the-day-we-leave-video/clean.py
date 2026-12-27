"""Remove only named intermediates. Keep the plates, recorded lines and exports."""

from pathlib import Path

root = Path(__file__).resolve().parent
scratch = root / "build"
if scratch.resolve() != scratch:
    raise RuntimeError("Refusing to clean a redirected directory")
for name in [
    "mix.wav",
    "voice.wav",
    "timing.json",
    "proof.jpg",
    "check.jpg",
    "listen.mp3",
    "test.mp3",
    "test.srt",
    "review.jpg",
]:
    (scratch / name).unlink(missing_ok=True)
