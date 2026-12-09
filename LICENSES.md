# Translation notices

The panel ships the public-domain translations bundled by [bible-rs](https://github.com/michaelshimeles/bible-rs). Text is converted from that project's `.bbl` files; nothing here is copied from a copyrighted translation.

## American Standard Version (ASV)

- License: Public Domain
- Source: bible-rs `data/translations/asv.bbl`

American Standard Version (1901). Public domain.

## Berean Standard Bible (BSB)

- License: Public Domain (dedicated April 30, 2023)
- Source: bible-rs `data/translations/bsb.bbl`

The Holy Bible, Berean Standard Bible, BSB is produced in cooperation with Bible Hub, Discovery Bible, OpenBible.com, and the Berean Bible Translation Committee. This text of God's Word has been dedicated to the public domain.

## Darby Translation (DBY)

- License: Public Domain
- Source: bible-rs `data/translations/dby.bbl`

The Holy Scriptures, a New Translation from the Original Languages by J. N. Darby (1890). Public domain.

## King James Version (KJV)

- License: Public Domain (outside the United Kingdom)
- Source: bible-rs `data/translations/kjv.bbl`

King James Version (1769 standardized text). Public domain outside the United Kingdom, where the Crown's letters patent apply.

## Webster Bible (WBS)

- License: Public Domain
- Source: bible-rs `data/translations/wbs.bbl`

The Holy Bible, Containing the Old and New Testaments, in the Common Version, with Amendments of the Language by Noah Webster, LL.D. (1833). Public domain.

## World English Bible (WEB)

- License: Public Domain
- Source: bible-rs `data/translations/web.bbl`

The World English Bible is in the public domain. “World English Bible” is a trademark of eBible.org.

## Young's Literal Translation (YLT)

- License: Public Domain
- Source: bible-rs `data/translations/ylt.bbl`

Young's Literal Translation (Robert Young, 1898). Public domain.

## King James Version + Apocrypha (KJVA)

- License: Public Domain (outside the United Kingdom)
- Source: eBible.org `eng-kjv` USFM, <https://ebible.org/Scriptures/eng-kjv_usfm.zip>

The 1769 KJV text with the books of the 1611 Apocrypha: 1 and 2 Esdras, Tobit, Judith, the Rest of Esther, Wisdom, Ecclesiasticus, Baruch (with the Epistle of Jeremiah), the Song of the Three, Susanna, Bel and the Dragon, the Prayer of Manasseh, and 1 and 2 Maccabees. The canonical 66 books in KJVA are the same text as the bundled KJV. Public domain outside the United Kingdom, where the Crown's letters patent apply.

## Brenton's Septuagint (additional books)

- License: Public Domain
- Source: eBible.org `eng-Brenton` USFM, <https://ebible.org/Scriptures/eng-Brenton_usfm.zip>

Sir Lancelot C. L. Brenton, *The Septuagint with Apocrypha: Greek and English* (1851). The panel takes 3 and 4 Maccabees, the Letter of Jeremiah and Psalm 151 from it.

## 1 Enoch and Jubilees

- License: Public Domain
- Translation: R. H. Charles, *The Apocrypha and Pseudepigrapha of the Old Testament* (Oxford, 1913)
- Source: verse-aligned JSON from <https://github.com/jaedenschafer/dead-sea-scrolls-english> (Charles's translation; the repository's formatting is CC BY 4.0)

Both books are canonical in the Ethiopian Orthodox Tewahedo Church. Charles's editorial brackets are kept.

## Gnostic Gospels (GNOS)

- License: mixed. Two texts are public domain; the rest are copyrighted scholarly translations, included with attribution. See below.
- Source: the *Gnostic Gospels* reading edition, <https://github.com/sybil-solutions/gnostic-gospels>, whose wiki carries the same text as its PDFs. Each translation is the one named by that edition.

| Text | Translator | Source |
| --- | --- | --- |
| Gospel of Thomas | Thomas O. Lambdin (1959) | <https://earlychristianwritings.com/text/thomas-lambdin.html> |
| Gospel of Mary | Mark M. Mattison (public domain) | <https://www.gospels.net/mary> |
| Gospel of Truth | Harold W. Attridge & George W. MacRae | <https://gnosis.org/naghamm/gostruth.html> |
| Apocryphon of John | Michael Waldstein & Frederik Wisse (long recension) | <https://gnosis.org/naghamm/apocjn-long.html> |
| Gospel of Philip | Wesley W. Isenberg | <https://earlychristianwritings.com/text/gospelphilip.html> |
| Gospel of Judas | Mark M. Mattison (public domain) | <https://www.gospels.net/judas> |
| Hypostasis of the Archons | Bentley Layton | <https://gnosis.org/naghamm/hypostas.html> |
| On the Origin of the World | Hans-Gebhard Bethge & Bentley Layton | <https://gnosis.org/naghamm/origin.html> |
| The Thunder, Perfect Mind | George W. MacRae | <https://gnosis.org/naghamm/thunder.html> |
| Dialogue of the Savior | Stephen Emmel | <https://gnosis.org/naghamm/dialog.html> |
| Gospel of the Egyptians | Alexander Böhlig & Frederik Wisse | <https://gnosis.org/naghamm/goseqypt.html> |

The Lambdin, Attridge & MacRae, Waldstein & Wisse, Isenberg, Layton, Bethge & Layton, MacRae, Emmel and Böhlig & Wisse translations come from the Coptic Gnostic Library Project and are published openly at the sites above; the translation text remains under that project's copyright. They are included here, with attribution, as a local reading edition. Check the rights before redistributing this data. The Mattison translations of Mary and Judas are public domain.

## Other languages (`data/cuvs.json` … `data/lut1912.json`)

From the USFM editions at eBible.org, built by `tools/fetch_world.sh`. Footnotes and cross references are dropped; the words of the text are not changed.

| Language | Translation | eBible id | Licence |
| --- | --- | --- | --- |
| Chinese | Chinese Union Version, simplified (和合本, 1919) | `cmn-cu89s` | Public domain |
| Hindi | Indian Revised Version © 2017–2019 Bridge Connectivity Solutions | `hin2017` | CC BY-SA 4.0 |
| Spanish | Reina-Valera 1909 | `spaRV1909` | Public domain |
| Arabic | Smith & Van Dyck (1865) | `arb-vd` | Public domain |
| French | Louis Segond 1910 | `fraLSG` | Public domain |
| Bengali | Indian Revised Version © 2018–2019 Bridge Connectivity Solutions | `benirv` | CC BY-SA 4.0 |
| Portuguese | Bíblia Livre © 2018 Diego Santos, Mario Sérgio e Marco Teles | `porbr2018` | CC BY 3.0 Brasil |
| Russian | Synodal Translation (1876) | `russyn` | Public domain |
| Indonesian | Alkitab Yang Terbuka © 2011–2024 YLSA-AYT | `indayt` | CC BY-NC-SA (non-commercial) |
| Urdu | Urdu Geo Version © 2019 | `urdgvu` | CC BY-NC-ND 4.0 (unaltered, not for sale) |
| German | Lutherbibel 1912 | `deu1912` | Public domain |

The Indonesian and Urdu editions may not be sold; the Urdu one may not be altered. This plugin is free and prints their words as published, which those licences allow. Check them before any commercial use.

## Literata

Copyright 2022 The Literata Project Authors (https://github.com/googlefonts/literata).
Licensed under the SIL Open Font License, Version 1.1. See `fonts/OFL.txt`.
