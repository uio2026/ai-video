# Export and covers

Check the delivered file, including transitions, the loudest or quietest passages and the closing credit when present. Match resolution, aspect ratio, timing and sound to the brief. Direct playback can establish motion and synchronization. Technical probes can confirm stream properties, and individual frames help diagnose clipping or glyph issues.

## Compressed copy

Keep the full-quality export as the master for later edits and re-encodes, and deliver a compressed copy beside it, named `<film>_compressed.mp4`. It is the copy for sharing and uploading. Encode it from the master, never from another lossy copy. Keep the resolution, frame rate, duration and audio unchanged. A good default is H.264 at CRF 20 with the slow preset, the audio stream copied, and the index moved to the front for streaming:

```
ffmpeg -i <film>.mp4 -map 0:v -map 0:a -c:v libx264 -preset slow -crf 20 -tune film -profile:v high -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -x264-params keyint=300 -c:a copy -movflags +faststart <film>_compressed.mp4
```

Use `-tune animation` instead of `-tune film` for flat-colour animation. On *Twilight of the Gods* this default reduced 2.6 GB to 1.0 GB (16.8 to 6.5 Mb/s) at SSIM 0.986. Check the copy before delivery:
- The duration, frame count and audio stream match the master.
- Sampled SSIM against the master is at least about 0.98.
- No banding in dark gradients and no softening of subtitles or fine texture on a few inspected frames.

If the copy fails, lower the CRF.

## JPEG delivery

Place both covers in the film folder. Compose each orientation separately so important text and artwork fit.

| File | Dimensions |
| --- | --- |
| `cover.jpg` | 1920×1080 |
| `cover-vertical.jpg` | 1080×1920 |

Use high-quality 4:4:4 JPEG. Pillow's `quality=92, subsampling=0` or FFmpeg's `-pix_fmt yuvj444p -q:v 2` are examples. Verify dimensions and chroma sampling on the saved files. Check the title and coloured text for clipping, compression artifacts and legibility.
