Where every word stands on the pages (`m/p-*.js`) and when it is said (`m/t-*.js`).

- `geo.py`, `map.py`: word places in the text PDFs, taken from the letter shapes while they are laid out, then numbered.
- `ros*.py`, `s2a.py`, `s2b.py`, `first.py`: word places in the scanned Mushafs (Hafs, Warsh, Qalun).
- `pp_place.py`, `pp_scan.py`: write the files the app reads.
- `../align/`: times of the words, with the speech model Abdou/quran-asr-tiny (MIT). `check.py` and `hear.py` test the result.

Verse and word numbers of Hafs, Warsh and Qalun: quran.ws quran-text (CC BY 4.0). Plain guide words: npm quran-json.
These only place taps and sound. The text on the pages is never changed or written by these tools.
