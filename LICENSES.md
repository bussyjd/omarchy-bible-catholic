# Translation notices

This Catholic edition of [Omarchy Bible](https://github.com/sybil-solutions/omarchy-bible) by 0xSero ships three public-domain Catholic translations. The words are taken from the published sources below by the tools in `tools/`. Nothing here is copied from a copyrighted translation, and the build does not rewrite the wording.

## Douay-Rheims (DRC)

- License: Public domain
- Edition: Douay-Rheims American Edition of 1899, the Challoner revision, translated from the Latin Vulgate
- Source: eBible.org `engDRA` USFM, <https://ebible.org/Scriptures/engDRA_usfm.zip>
- Built by `tools/fetch_catholic.sh` and `tools/build_drc.py`

The 73-book text, including Tobit, Judith, Esther with its Greek chapters, 1 and 2 Maccabees, Wisdom, Sirach, Baruch with the Letter of Jeremiah as chapter 6, and Daniel with Susanna and Bel. Psalm numbers are the Vulgate numbers. Public domain.

## Bible Crampon 1923 (CRAMPON)

- License: Public domain
- Translation: Canon Augustin Crampon, 1923 Catholic edition
- Source: CrossWire SWORD module `FreCrampon` (Catholic2 versification), <https://crosswire.org/ftpmirror/pub/sword/packages/rawzip/FreCrampon.zip>
- Module text source: <https://fr.wikisource.org/wiki/Bible_Crampon_1923>
- Built by `tools/fetch_catholic.sh` and `tools/build_sword.py` (read with pysword 0.2.8, then parsed as OSIS)

Footnotes and cross references are dropped. The module's own verse records are kept, including its Catholic2 psalm numbers (the Hebrew numbering). Baruch 6 is the Letter of Jeremiah. In this module the letter's later verses are carried in the Baruch 6:9 record; the words are the module's words.

## Torres Amat (TORRES)

- License: Public domain. The Emendatio transcription of the printed book is dedicated under CC0-1.0.
- Translation: Félix Torres Amat
- Printed edition: Barcelona, Montaner y Simón, 1883–1884
- Source: CrossWire SWORD module `SpaTorresAmat1884` (Vulg versification), <https://crosswire.org/ftpmirror/pub/sword/packages/rawzip/SpaTorresAmat1884.zip>
- Module text source: <https://emendatio.reverdin.eu/bibles/es-torres-amat-1884/>
- Built by `tools/fetch_catholic.sh` and `tools/build_sword.py`

Psalm numbers are the Vulgate numbers. The module does not publish book titles, so the library uses the ordinary Spanish names of the Catholic books. The verse text is unchanged.

## Literata

Copyright 2022 The Literata Project Authors (https://github.com/googlefonts/literata).
Licensed under the SIL Open Font License, Version 1.1. See `fonts/OFL.txt`.
