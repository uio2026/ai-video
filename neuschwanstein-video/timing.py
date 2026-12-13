from voice import lines, wavfile
import math

FPS = 24
cuts = [0, 3, 7, 10, 14, 16, 18, 24, 26, 29, 32, 34, 35, 37, 39]
dur = [len(wavfile.read(f"build/{j}.wav")[1]) / 48000 for j in range(len(lines))]
cues = []
t = 1.85
for j, d in enumerate(dur):
    cues.append(t)
    t += d + (1.24 if j + 1 in cuts else 0.54)
DURATION = math.ceil(t + 2.8)
times = [0] + [cues[j] - 0.67 for j in cuts[1:-1]] + [DURATION]


def stamp(t):
    ms = round(t * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


if __name__ == "__main__":
    print(times)
