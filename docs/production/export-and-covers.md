# Export and covers

Check the delivered file, including transitions, the loudest or quietest passages and the closing credit when present. Match resolution, aspect ratio, timing and sound to the brief. Direct playback can establish motion and synchronization. Technical probes can confirm stream properties, and individual frames help diagnose clipping or glyph issues.

## The video file

Deliver one compressed file, `<film>.mp4`, for sharing and uploading. No full-quality master is needed: a later edit is rendered again from the source.

Compress the picture only once. Encode each shot straight from the renderer at delivery quality, then join the shots and add the sound without encoding the picture again (`-c:v copy`). A good default is H.264 at CRF 20 with the slow preset, and the index moved to the front for streaming:

```
-c:v libx264 -preset slow -crf 20 -tune film -profile:v high -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -x264-params keyint=300
```

Use `-tune animation` instead of `-tune film` for flat-colour animation. Check the file before delivery:
- The duration, frame count and sound match the timeline and the mix.
- A sample of its frames, compared with the same frames drawn afresh by the renderer, reaches an SSIM of at least about 0.98.
- No banding in dark gradients and no softening of subtitles or fine texture on a few inspected frames.

If it fails, lower the CRF and render the affected shots again.

If the user asks for a master too, name the compressed copy `<film>_compressed.mp4` and encode it from the master, never from another lossy copy.

## JPEG delivery

Place both covers in the film folder. Compose each orientation separately so important text and artwork fit.

| File | Dimensions |
| --- | --- |
| `cover.jpg` | 1920×1080 |
| `cover-vertical.jpg` | 1080×1920 |

Use high-quality 4:4:4 JPEG. Pillow's `quality=92, subsampling=0` or FFmpeg's `-pix_fmt yuvj444p -q:v 2` are examples. Verify dimensions and chroma sampling on the saved files. Check the title and coloured text for clipping, compression artifacts and legibility.
