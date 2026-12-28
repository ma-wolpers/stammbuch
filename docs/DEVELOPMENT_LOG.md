# Development Log (stammbuch)

## [Unreleased]
- **`retention_texts` (2026-12-28).** Aus Kartographs `retention_texts`, weil der Korrektor dieselben Sätze braucht. Kein CHANGELOG-Eintrag.
- **`subject_name_for_short` (2026-12-28).** Korrektor zeigt das Fach einer Klausur ausgeschrieben, im Kurs steht nur das Kürzel. Kein CHANGELOG-Eintrag.
- **`Deferral.decided_on` (2026-12-28).** Neue Zurückstellungen liegen in der Zukunft und reichen höchstens ein Jahr; sonst wäre die Frist beliebig umgehbar und ein Tippfehler im Jahr fiele nicht auf. Läufe eines Tages zählt das Protokoll zusammen. Kein CHANGELOG-Eintrag.
- **`retention_ledger` und `mask_names` (2026-12-28).** Beides brauchen Kartograph und Korrektor beim Löschen gleich, darum hier statt zweimal. Kein CHANGELOG-Eintrag.
- **Einstellungen der Löschfristen (2026-12-28).** `RetentionPolicy.from_settings`/`to_settings` sind die eine Quelle für Schlüssel und Standardwerte; bw-gui zeigt nur die Felder und prüft, dass die Schlüssel passen. Ein unbrauchbarer Wert ist ein Fehler, nie still der Standard. `collections.abc` ist dafür bewusst in der Liste erlaubter Importe. Kein CHANGELOG-Eintrag.
- **`SchoolTerm.shifted` (2026-12-28).** Nachbarhalbjahre für die Auswahl beim Anlegen eines Kurses im Kartograph. Kein CHANGELOG-Eintrag.
- **`learning_group` (2026-12-28).** Namens- und Stufenregel aus Kursplaners `validators.py`, weil Kartographs Register Lerngruppen genauso benennen muss. Neu: `group_name_key` (Groß- und Kleinschreibung macht keine neue Gruppe). Kein CHANGELOG-Eintrag.
- **`SchoolTerm.school_half` (2026-12-28, Nutzerentscheidung „Schulhalbjahr drucken“).** Die Ziffer im Code zählt im Kalenderjahr, Texte für Menschen brauchen die Zählung im Schuljahr. Kein CHANGELOG-Eintrag.
- **Erste Fassung (2026-12-27).** Fachkürzel aus Kursplaners `course_subject.py`. Namensabgleich als Vereinigung von Kartographs `normalize_name` (trennt auch an Komma und Semikolon) und Korrektors `name_words` (dreht „Nachname, Vorname“ um); neu ist, dass zerlegte Umlaute (NFD, z. B. aus macOS-Archiven) wie zusammengesetzte behandelt werden. `SchoolTerm.school_year` ersetzt Kursplaners `schoolyear_from_term`, das `27-1` dem Jahr 2027/28 zuordnete. Neu: `CourseKey` und die Fristregel (Nutzerentscheidungen: 6 Wochen nach Schuljahresende, 14 Tage Vorwarnung, Rest „verwürfelt“ oder „nichts“).
