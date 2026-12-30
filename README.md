# Stammbuch

Gemeinsame Regeln der Programmfamilie, ohne Oberfläche und ohne Dateizugriff:

- **Kursschlüssel** aus Fachkürzel, Lerngruppe und Halbjahr (`Mat gr6 26-2`)
- **Halbjahr und Schuljahr** (`26-2` und `27-1` gehören beide zu 2026/27)
- **Lerngruppen-Name und Stufe** (`lila 5` → `lila-5`, Stufe 1 bis 13)
- **Fachkürzel** (Mathematik → Mat)
- **Namensabgleich** (Müller = Mueller, „Nachname, Vorname“ wird umgedreht)
- **Löschfristen**: ab wann personenbezogene Daten eines Schuljahrs zu löschen sind
- **Punkteschritt**: in welchen Schritten Punkte vergeben werden (0,5 = halbe Punkte)
- **Ankreuz-Wertung**: wie aus Kreuzen Punkte werden (je Kreuz, mit Abzug, alles oder nichts)

Stammbuch speichert selbst nichts. Personen, Lerngruppen, Noten und Klausuren liegen in den Programmen.

## Einbinden

Als Nachbar-Ordner, bearbeitbar installiert. In der `requirements.txt` des Programms, vor `-e .`:

```
-e ../stammbuch
```

## Entwickeln

```
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements-dev.txt -e .
.venv/Scripts/python -m pytest
.venv/Scripts/python -m ruff check .
```
