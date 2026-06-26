# marketing-automation

Genererer kanal-specifikt markedsføringsindhold ud fra en kampagnebriefing. Et enkelt input producerer færdigt indhold til LinkedIn, email og Instagram på én gang.

## Hvad det gør

- Tager en kampagnebriefing med virksomhed, produkt, målgruppe og fordele
- Genererer tilpasset indhold per kanal med korrekt tone og format
- Klar til publicering uden manuel redigering

## Kør det

```bash
python3 marketing.py
```

## Struktur

```
marketing.py   # pipeline — definerer kampagne og orkestrerer generering
client.py      # håndterer indholdsgeneration per kanal og kampagnetype
```
