"""The Grimms' own words in the play, with the edition and the page where they can be read. checks.py compares them with the script."""
W = 'https://de.wikisource.org/wiki/'
QUOTES = [      # (year, words as printed, words in the play, where)
 (1812, 'zum Wahrzeichen bring mir seine Lunge und seine Leber mit', 'Zum Wahrzeichen bring mir seine Lunge und seine Leber mit', W + 'Sneewittchen_(Schneeweißchen)_(1812)'),
 (1819, 'jeden für das Kinderalter nicht passenden Ausdruck in dieser neuen Auflage sorgfältig gelöscht', 'jeden für das Kinderalter nicht passenden Ausdruck in dieser neuen Auflage sorgfältig gelöscht', W + 'Kinder-_und_Haus-Märchen_Band_1_(1819)'),
 (1812, 'alle Tage', 'alle Tage', W + 'Rapunzel_(1812)'),
 (1812, 'sag’ sie mir doch Frau Gothel, meine Kleiderchen werden mir so eng und wollen nicht mehr passen', 'Sag’ Sie mir doch, Frau Gothel, meine Kleiderchen werden mir so eng und wollen nicht mehr passen', W + 'Rapunzel_(1812)'),
 (1812, 'Ach du gottloses Kind', 'Ach du gottloses Kind', W + 'Rapunzel_(1812)'),
 (1819, 'sag’ sie mir doch Frau Gothel, sie wird mir viel schwerer heraufzuziehen als der junge König', 'Sag’ Sie mir doch, Frau Gothel, Sie wird mir viel schwerer heraufzuziehen als der junge König', W + 'Rapunzel_(1819)'),
 (1812, 'warf sie ihn bratsch! an die Wand', 'warf sie ihn bratsch! an die Wand', W + 'Der_Froschkönig_oder_der_eiserne_Heinrich_(1812)'),
 (1812, 'Wie Kinder Schlachtens mit einander gespielt haben', 'Wie Kinder Schlachtens mit einander gespielt haben', W + 'Wie_Kinder_Schlachtens_mit_einander_gespielt_haben_(1812)'),
]
