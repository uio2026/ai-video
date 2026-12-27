# Credits

Directed by Uio. Script, pictures, music and code by Claude. Original work is under [CC BY-NC 4.0](../../LICENSE-CONTENT.md); the code is under [MIT](../../LICENSE).

## Sound

- Music and sound effects written for this film and synthesized in `score.py`
- Voice: [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M), voice `af_bella`, Apache License 2.0

## Type and software

- [Unbounded](https://fonts.google.com/specimen/Unbounded), [Figtree](https://fonts.google.com/specimen/Figtree), [JetBrains Mono](https://fonts.google.com/specimen/JetBrains+Mono) and [Noto Sans SC](https://fonts.google.com/noto/specimen/Noto+Sans+SC), under the SIL Open Font License
- ModernGL, Skia through skia-python, OpenCV, NumPy, SciPy, Pillow and FFmpeg

## Facts

Checked in December 2026.

- Apple's M4 has 28 billion transistors: [Apple](https://www.apple.com/newsroom/2024/05/apple-introduces-m4-chip/). At one a second that is 887 years of counting.
- More than a billion instructions in one click: a click lasts about a tenth of a second. One core at 4 GHz has 400 million ticks in that time and can finish up to eight instructions in each ([Tom's Hardware on Zen 5](https://www.tomshardware.com/pc-components/cpus/amd-deep-dives-zen-5-ryzen-9000-and-strix-point-cpu-rdna-35-gpu-and-xdna-2-architectures/4)), and there are several cores.
- Silicon for wafers is 99.9999999 % pure or better: [Wikipedia](https://en.wikipedia.org/wiki/Wafer_(electronics)), [MKS](https://www.mks.com/n/silicon-wafer-production)
- Claude Shannon's thesis of 1937, when he was 21: [Wikipedia](https://en.wikipedia.org/wiki/A_Symbolic_Analysis_of_Relay_and_Switching_Circuits), [History of Information](https://historyofinformation.com/detail.php?entryid=745)
- Main memory is refreshed at least every 64 thousandths of a second, about fifteen times a second: [HiRA](https://arxiv.org/pdf/2209.10198), [Wikipedia](https://en.wikipedia.org/wiki/Memory_refresh)
- In a four-billionth of a second light goes 7.5 cm.
- Ariane 5, flight 501, 4 June 1996: [the Inquiry Board's report](https://www-users.cse.umn.edu/~arnold/disasters/ariane5rep.html), [ESA](https://www.esa.int/Newsroom/Press_Releases/Ariane_501_-_Presentation_of_Inquiry_Board_report)
- Ada Lovelace, Note G, 1843, "It can do whatever we know how to order it to perform": [Yale](https://www.cs.yale.edu/homes/tap/Files/ada-lovelace-notes.html), [Bodleian Libraries](https://blogs.bodleian.ox.ac.uk/adalovelace/2018/07/26/ada-lovelace-and-the-analytical-engine/)
- 86 billion neurons in a human brain: [Azevedo and others, 2009](https://pubmed.ncbi.nlm.nih.gov/19226510/)
- The idiot waits about 370 seconds. At four billion ticks a second that is about one and a half trillion.
- The joke about the milk and the eggs is an old one among programmers; nobody knows who told it first.

## What is simplified

- A real gate has more parts than two switches in a row. The film leaves out the parts that hold the output high while the way to the ground is closed. In today's chips they are switches too, of the opposite kind.
- The memory of two gates is drawn without the wires that write to it.
- Real processors begin many instructions in one tick, guess what comes next and do things out of order. The result is the same as if one finger had gone down the list.
- The five-line program uses an invented machine code.
- "A few thousandths of a second" for each program is typical. The operating system changes it all the time, and most programs are asleep.
- A real click also passes through the USB controller, a driver and the graphics card, which works out many dots at once. The film's wall has 2,304 of them; a full screen has about two million or more.
- The rocket is a toy and not a model of Ariane 5. The report describes two guidance computers, one as a reserve; both stopped for the same reason within a moment of each other.
- The network that writes poems is drawn with five layers. Real ones have far more, and each line has a weight.
