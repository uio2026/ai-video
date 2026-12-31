# Subtitles

Adapt the type and transitions to the film while keeping captions synchronized, readable and clear of faces, diagrams and other essential details.

## Bilingual defaults

Use compact, centered lower thirds. Set English above Chinese in medium weight with clear line spacing. Take the colours from the film's own palette. White English over soft gold Chinese is safe on dark pictures, but 48 films already look like that, so use it only where gold belongs. A subtle dark shadow over the picture usually provides enough contrast without a panel, border, separator or decorative bar. On a plain designed background, one ink for both languages is calmer, with the Chinese a little lighter. On strong backgrounds such as orange, leave both at full strength.

At 1080p, start around 34 px for English and 31 px for Chinese. Keep the block within about 1640 px and leave at least 40 px below the last line. Scale for other formats. Keep each language on one line where possible. Split long sentences at natural phrase boundaries and reduce the type size slightly only as needed. Use restrained fades.

## Shared script format

For bilingual projects using the shared `script.json` pipeline, align the ` | ` phrase boundaries in `en` and `zh`. When supplying custom `say` wording, give each phrase its own list item without separators. The item count must match the phrase count.

## Files

Write the subtitle files to `out/subtitles/`, one for each language and one with both, such as `out/subtitles/<film>.en.srt`, `<film>.zh.srt` and `<film>.en-zh.srt`.

## Review

Check short and long phrases against the spoken timing. Look for wrapping, clipping, low contrast, missing CJK glyphs and overlap with important details in the rendered film.
