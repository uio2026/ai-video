# The Stone at the Bottom of the Sea · 海底的石币 (film 51): production plan

Design: [six-films design](../specs/2026-12-22-six-films-design.md), section 51. Folder `money-video`. Male narrator, Kokoro `am_fenrir`.

## Rules for this film

- Yap is shown as an intelligent system. The joke is always on us, never on the islanders. The fine with the black crosses was forced labour under a colonial government; say so plainly.
- The myth of barter is told with its counter-argument: people did barter, but nobody has found an economy that ran on it before money.
- Hungary in 1946 is told soberly, without a joke near it.
- No investment advice. Cryptocurrency is described and not judged.
- Every note, coin and seal on screen is an original design. No real currency is reproduced.
- Look: the film is an engraving that moves. Nothing like the prints of 49 (flat colour plates) or the candlelight of 50.

## Facts found

- The sunken stone: W. H. Furness, *The Island of Stone Money*, 1910, pages 96 to 98: a stone for the family of a village near Fatumak's, cut loose from a raft in a storm; everybody testified; a few hundred feet of water ought not to affect its value. [Internet Archive](https://archive.org/details/cu31924023500543)
- The crosses: the same book, pages 99 and 100. The German government fined the districts for not mending the roads by painting black crosses on their best stones; the roads were mended; the crosses were wiped off.
- Quarried on Palau, about 250 miles (400 km) away; ownership kept in public memory; value from size, shape, quality and the risk of the voyage: [Fitzpatrick and McKeon 2020](https://ideas.repec.org/a/bla/ecanth/v7y2020i1p7-21.html), [Science News](https://www.sciencenews.org/article/yap-stone-money-bitcoin-blockchain-cryptocurrency)
- Yap uses the US dollar, and the stones still change owners for customs and gifts: [NPR](https://www.npr.org/transcripts/131934618)
- Barter: Caroline Humphrey 1985, quoted in [History News Network](https://historynewsnetwork.org/article/162141); a reply by George Selgin: [Cato](https://www.cato.org/blog/myth-myth-barter)
- Kushim, about 3200 to 3000 BC, barley for a brewery; the name may be a person or an office: [Guinness World Records](https://www.guinnessworldrecords.com/news/2026/8/sanga-kushim-why-the-first-person-in-recorded-history-was-an-accountant)
- One shekel of silver was reckoned as 300 litres of barley; prices in silver more than two thousand years before coins: [Cripps, CDLJ 2017](https://cdli.mpiwg-berlin.mpg.de/articles/cdlj/2017-2.pdf), [Hudson](https://www.imtfi.uci.edu/files/docs/2013/hudson.pdf)
- First coins in Lydia, electrum, a lion's head, about 650 to 600 BC: [World History Encyclopedia](https://www.worldhistory.org/image/5877/the-earliest-coins-from-lydia/)
- Tally sticks: split in two; burned on 16 October 1834 and the Houses of Parliament with them: [Wikipedia](https://en.wikipedia.org/wiki/Burning_of_Parliament)
- Jiaozi: iron coins in Sichuan, deposits and receipts, state issue from 1024: [Wikipedia](https://en.wikipedia.org/wiki/Jiaozi_(currency)), [World History Encyclopedia](https://www.worldhistory.org/article/3002/paper-money-in-song-china/)
- Marco Polo and "the Secret of Alchemy": Yule and Cordier's translation, book 2, chapter 24: [Project Gutenberg](https://www.gutenberg.org/ebooks/10636)
- Goldsmiths in London, receipts that circulated, and lending: [Wikipedia, goldsmith banker](https://en.wikipedia.org/wiki/Goldsmith_banker)
- Banks create deposits by lending; 97 % of broad money in Britain was deposits; limits: [Bank of England 2014](https://www.bankofengland.co.uk/quarterly-bulletin/2014/q1/money-creation-in-the-modern-economy)
- Hungary, July 1946: prices doubled about every 15 hours; the largest note issued was 10^20 pengő: [Wikipedia](https://en.wikipedia.org/wiki/Hungarian_peng%C5%91), [Kumar, Johns Hopkins](https://sites.krieger.jhu.edu/iae/files/2017/04/Vinitha_Kumar_Hungary.pdf)
- The Bank of France and the labelled drawers in New York, 1932: [Friedman 1991](https://miltonfriedman.hoover.org/internal/media/dispatcher/215061/full)
- 15 August 1971, 35 dollars an ounce: [Federal Reserve History](https://www.federalreservehistory.org/essays/gold-convertibility-ends). Nixon's worry about *Bonanza*: [PBS](https://www.pbs.org/wgbh/commandingheights/shared/minitext/ess_nixongold.html); one author remembers *Gunsmoke*, so the film says "a popular Western"

## Look, planned

- The film is one engraved banknote after another. Own renderer in ModernGL (`engrave.py`): solid objects are ray-marched, and shaded only with lines that lie on their surface; the lines swell where it is dark, and a second and third set cross them in shadow. Guilloche borders, rosettes and numerals are drawn as curves that move.
- One ink for each age, on tinted paper: sea blue for Yap, clay red for Mesopotamia, olive gold for Lydia, brown for the tally, plum for Song China, black for the bank, grey for Hungary, green for New York, violet for the present.
- Captions stand in the plain margin under the note. The serial number in the corner is the number of the frame.
- Running joke: the portrait on the sea notes is a fish, who lives beside the stone and is its only witness. It looks like the governor of a central bank.
- Sound: a small ensemble with coins, a printing press and a counting machine as percussion. The sea is a low chord that returns with the stone.

## Steps

- [x] Facts and script
- [x] Voice
- [x] Look, picture
- [x] Sound
- [x] Export, covers, checks
- [x] Papers and commit
