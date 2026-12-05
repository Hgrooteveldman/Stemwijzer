# Stemwijzer

Een stemwijzer die politieke keuzes inzichtelijk maakt in plaats van alleen voorkeuren te registreren: bij elk antwoord zie je wat het betekent en wat het kost, met bronnen (verkiezingsprogramma's en CPB-doorrekeningen).

- **Website:** https://hgrooteveldman.github.io/Stemwijzer/ (stemwijzer met gevolgen)
- **Klassieke versie:** https://hgrooteveldman.github.io/Stemwijzer/klassiek.html
- **Losse bestanden (werken offline):** `docs/download/`
- **Als app installeren:** open de website en kies "Installeren" (Chrome/Edge) of "Zet op beginscherm" (Safari op iPhone).

Antwoorden worden alleen in de browser van de gebruiker bewaard (localStorage). Er gaat niets naar een server.

## Structuur

| Map | Inhoud |
|---|---|
| `docs/` | De website (GitHub Pages): `index.html` (met gevolgen), `klassiek.html`, `data.json` |
| `data/codes.tsv` | Codering van de partijprogramma's per vraag, met citaat en pagina |
| `build/` | Vragen (`issues.json`), CPB-overlay, haalbaarheid, gevolgen (`impl.py`) en bouwscripts |

## Bijwerken

```sh
python3 build/impl.py        # gevolgenteksten -> build/impl.json
python3 build/build.py       # alles -> docs/data.json
python3 build/standalone.py  # losse html-bestanden -> docs/download/
python3 build/pwa.py         # installeerbare webapp: manifest, iconen, service worker
```

Commit en push naar `main`; GitHub Pages zet de nieuwe versie binnen een minuut online.
