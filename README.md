# Tømmekalender

**Adresse:** https://enurpriv.github.io/tommekalender/
**Kalenderlenke:** https://enurpriv.github.io/tommekalender/tommekalender.ics

## Hva programmet gjør
Henter MOVARs tømmedager for hjemmeadressen hver natt og lager en kalenderfil som Google Kalender abonnerer på.
Flytter MOVAR en hentedag, forsvinner den gamle datoen fra kalenderen og den nye kommer inn av seg selv.
Nettsiden viser de neste tømmingene og lenken du legger inn i Google Kalender.
Den gule «?» øverst til høyre åpner hjelpen: kom i gang, hvordan du legger kalenderen inn på PC og mobil, hvordan det virker, og tips.
Nederst står versjonen og når datoene sist ble hentet fra MOVAR.

## Slik virker det
1. GitHub kjører `hent_tommedager.py` hver natt (se `.github/workflows/hent-tommedager.yml`).
2. Programmet slår opp adressen hos Kartverket og henter datoene fra Min Renovasjon, som MOVAR bruker.
3. Resultatet lagres i `tommekalender.ics` (for kalenderen) og `tommedager.json` (datoene og hentetidspunktet, for nettsiden).
4. Passerte tømminger blir liggende i kalenderen i 60 dager.

MOVAR oppgir bare de neste par tømmingene for hver avfallstype, så kalenderen viser omtrent en måned frem.

## Adressen
Adressen ligger som hemmeligheten `ADRESSE` under Settings → Secrets and variables → Actions,
skrevet som «Gate 1, Kommune». Den står ikke i noen fil og vises ikke på nettet.

## Filer
| Fil | Hva den er |
| --- | --- |
| `index.html` | Nettsiden |
| `hent_tommedager.py` | Henter datoene og lager kalenderfilen |
| `.github/workflows/hent-tommedager.yml` | Sier når GitHub skal hente datoene |
| `tommekalender.ics` | Kalenderfilen (lages automatisk) |
| `tommedager.json` | Datoene for nettsiden (lages automatisk) |

## Versjon
1.1 (25.12.2026): lenken «Alle programmer» er fjernet fra siden.

1.0 (25.12.2026): versjonsnummer, hentetidspunkt, gul «?»-hjelp med signatur «Et Enur-program», og ingen spor av GitHub eller navn i selve programmet.

## Deling
Deles ikke (eget valg). Kalenderen viser hentedagene for hjemmeadressen.

## Status
I bruk.

Del av Runes programsamling – se startsiden https://enurpriv.github.io
