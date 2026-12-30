# Agent Guardrails (stammbuch)

1. **Rein.** Kein Tk, kein Dateizugriff, keine Uhr, keine Abhängigkeiten. „Heute“ wird immer übergeben. `tests/test_package_is_pure.py` prüft das; ein neuer Import wird dort bewusst erlaubt.
2. **Nur gemeinsame Regeln.** Hierher gehört, was mindestens zwei Programme gleich entscheiden müssen. Fachdaten und Ports bleiben in den Programmen.
3. **Keine Gegenrichtung.** Stammbuch importiert kein Programm der Familie.
4. **Nie raten.** Lesefunktionen werfen `ValueError` oder liefern `None`, nie einen ähnlichen Treffer.
5. **Alle Nutzer prüfen.** Die Programme installieren diesen Ordner bearbeitbar, jede Änderung wirkt sofort in allen. Nach einer Änderung laufen auch die betroffenen Tests in Kursplaner, Kartograph, Korrektor und Blattwerk.
6. **Nur erfundene Namen** in Tests und Beispielen.
7. **Doku im selben Commit:** `docs/ARCHITEKTUR.md` beschreibt den Ist-Zustand, `docs/DEVELOPMENT_LOG.md` jede Änderung, `CHANGELOG.md` nur, was in den Programmen sichtbar wird. Rein Internes trägt im Log den Satz „Kein CHANGELOG-Eintrag“.
8. Höchstens 300 Code-Zeilen je Datei. Push erfolgt durch den Nutzer.
