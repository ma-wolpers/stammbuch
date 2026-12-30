# Architektur (Ist-Zustand)

## Warum ein eigenes Paket

Kursplaner, Kartograph, Korrektor und Blattwerk müssen denselben Kurs meinen, dasselbe Schuljahr ausrechnen, dieselbe Frist anwenden und Kreuze gleich werten. Sie dürfen sich gegenseitig nicht importieren, und bw-gui ist ein Oberflächen-Baukasten. Darum liegen diese Regeln hier, rein und ohne Abhängigkeiten.

## Module

| Modul | Inhalt | Kennt |
|---|---|---|
| `subjects` | Standardfächer und Kürzel | – |
| `school_term` | `SchoolTerm` (Halbjahr), `SchoolYear`, `SchoolYearEnd` | – |
| `course_key` | `CourseKey` (`same_course`: Gruppe über `group_name_key`) | `school_term`, `learning_group` |
| `learning_group` | Name und Stufe einer Lerngruppe | – |
| `names` | `name_words`, `mask_names` (Namen in Freitexten ersetzen) | – |
| `retention` | `RetentionPolicy` (auch als Einstellungswerte), `RetentionStatus`, `Deferral` | `school_term` |
| `retention_ledger` | `RetentionLedger`: Zurückstellungen und Protokoll der Löschläufe, nur als Daten | `retention` |
| `retention_texts` | Sätze, die aus der Frist folgen: Zustand, Reihenfolge, Hinweiszeile, nächster Termin | `retention` |
| `point_step` | kleinster Punkteschritt: Stufen, Standard 0,5, Lesen des Einstellungswerts, `fits_step`/`fits_task` | – |
| `checkbox_scoring` | Ankreuz-Wertung: Schlüssel, Anteil je Kästchen (`box_share`, `share_fits`), Formel `checkbox_points` | `point_step` |

## Invarianten

- **Halbjahr:** `JJ-H` trägt das Kalenderjahr, in dem es beginnt. `26-2` läuft von Sommer 2026 bis Winter 2027, `27-1` von Februar bis Sommer 2027. Beide liegen im Schuljahr 2026/27. Niemand außer `SchoolTerm.school_year` rechnet das aus. Gedruckt wird das Schulhalbjahr (`school_half`): `26-2` ist das 1., `27-1` das 2.
- **Halbjahr eines Tages:** `SchoolTerm.containing` schätzt nach Monaten. Genaue Grenzen kommen aus dem Ferienkalender im Kursplaner.
- **Kursschlüssel:** genau drei Teile ohne Leerzeichen, Text und Objekt sind verlustfrei ineinander überführbar. Das Kürzel wird nicht gegen die Fachliste geprüft, damit alte Schlüssel lesbar bleiben.
- **Frist:** fällig = letzter Schultag des Schuljahrs + `grace_days`. Eine Zurückstellung verschiebt nur nach hinten, braucht einen Grund und reicht höchstens ein Jahr (`Deferral.decided_on`). `hold_years` verlängert für Abschlussprüfungen.
- **Protokoll:** nur Tag, Programm und Anzahl. Mit einem gelöschten Eintrag verschwindet auch der Grund seiner Zurückstellung.
- **Beschädigte Zurückstellungen** sind ein Fehler; sie gelten nie als „keine“, sonst stünden noch gebrauchte Daten zum Löschen an.
- **Namen ersetzen:** nur ganze Wörter ab zwei Buchstaben. GRENZE: Ein Vorname, der auch ein gewöhnliches Wort ist, wird mit ersetzt; Verschreibungen und unbekannte Spitznamen bleiben stehen. Darum gibt `mask_names` die Treffer zum Prüfen zurück.
- **Punkteschritt:** gehört dem Nutzer, nicht der Klausur. Jedes Programm speichert den Rohwert unter `POINT_STEP_KEY`; fehlt er, gilt 0,5, ein unlesbarer ist ein Fehler. Die volle Punktzahl einer Aufgabe passt immer (`fits_task`), damit eine Aufgabe mit 2,25 P wertbar bleibt. Blattwerk warnt schon beim Schreiben (`KL019`), der Korrektor prüft beim Bewerten.
- **Ankreuz-Wertung:** Anteil = Punkte ÷ richtige Kästchen, ungerundet; nur das Ergebnis wird auf 0,01 gerundet. Ein Anteil passt, wenn jedes mögliche Ergebnis auf dem Schritt liegt (`share_fits`). Schreibweisen und Beschriftungen sind Blattwerks, das Lesen der Kästchen ist des Korrektors.
- **Die Frist erlaubt nichts.** Ankündigen, Bestätigen und Löschen liegt in den Programmen; gelöscht wird nie ohne Bestätigung.
