"""Henter MOVARs tømmedager for én adresse og lager en kalenderfil.

Adressen leses fra GitHub-hemmeligheten ADRESSE, for eksempel "Gateveien 1, Våler".
Den skrives aldri til noen fil, så den vises ikke på nettet.

Resultat:
  tommekalender.ics  – kalenderfil som Google Kalender abonnerer på
  tommedager.json    – de samme datoene og tidspunktet de ble hentet, for nettsiden
"""
import hashlib, json, os, sys, urllib.parse, urllib.request
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

# Min Renovasjon (Norkart) er tjenesten MOVAR-kommunene bruker for hentekalenderen.
MIN_RENOVASJON = "https://norkartrenovasjon.azurewebsites.net/proxyserver.ashx?server="
API = "https://komteksky.norkart.no/MinRenovasjon.Api/api/"
APP_NOKKEL = "AE13DEEC-804F-4615-A74E-B4FAC11F0A30"  # offentlig nøkkel fra Min Renovasjon-appen
BEHOLD_PASSERTE_DAGER = 60  # passerte tømminger blir liggende i kalenderen så lenge


def hent(url, headers=None):
    req = urllib.request.Request(url, headers={"User-Agent": "tommekalender", **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as svar:
        return json.loads(svar.read().decode("utf-8"))


def finn_adresse(tekst):
    """Slår opp adressen i Kartverkets adresseregister for å få gatekode og kommunenummer."""
    gate, _, kommune = (d.strip() for d in tekst.partition(","))
    sok = urllib.parse.urlencode({"sok": gate, "treffPerSide": 20})
    treff = hent("https://ws.geonorge.no/adresser/v1/sok?" + sok)["adresser"]
    if kommune:
        treff = [a for a in treff if a["kommunenavn"].lower() == kommune.lower()]
    if len(treff) != 1:
        sys.exit(f"Fant {len(treff)} adresser som passer. Skriv ADRESSE som «Gate 1, Kommune».")
    return treff[0]


def hent_tommedager(adr):
    k = adr["kommunenummer"]
    hode = {"RenovasjonAppKey": APP_NOKKEL, "Kommunenr": k}
    navn = {f["Id"]: f["Navn"] for f in hent(MIN_RENOVASJON + API + "fraksjoner/", hode)}
    q = urllib.parse.urlencode({"kommunenr": k, "gatenavn": adr["adressenavn"],
                                "gatekode": adr["adressekode"], "husnr": adr["nummer"]})
    kalender = hent(MIN_RENOVASJON + API + "tommekalender/?" + q, hode)
    dager = {}  # dato -> liste med avfallstyper
    for f in kalender:
        for d in f["Tommedatoer"]:
            dager.setdefault(d[:10], []).append(navn.get(f["FraksjonId"], "Avfall"))
    return dager


def lag_ics(dager):
    linjer = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Enur//Tommekalender//NO",
              "CALSCALE:GREGORIAN", "METHOD:PUBLISH", "X-WR-CALNAME:Tømmedager",
              "X-WR-TIMEZONE:Europe/Oslo", "REFRESH-INTERVAL;VALUE=DURATION:PT12H",
              "X-PUBLISHED-TTL:PT12H"]
    for dato in sorted(dager):
        d = dato.replace("-", "")
        neste = (date.fromisoformat(dato) + timedelta(days=1)).strftime("%Y%m%d")
        tittel = "🗑️ " + ", ".join(dager[dato])
        # Fast ID per dag og innhold: endres noe, blir den gamle hendelsen borte og en ny kommer.
        merke = hashlib.sha1(tittel.encode()).hexdigest()[:8]
        linjer += ["BEGIN:VEVENT",
                   f"UID:{d}-{merke}@tommekalender.enur",
                   f"DTSTAMP:{d}T000000Z",
                   f"DTSTART;VALUE=DATE:{d}", f"DTEND;VALUE=DATE:{neste}",
                   "SUMMARY:" + tittel,
                   "TRANSP:TRANSPARENT", "END:VEVENT"]
    linjer.append("END:VCALENDAR")
    return "\r\n".join(linjer) + "\r\n"


def main():
    adressetekst = os.environ.get("ADRESSE", "").strip()
    if not adressetekst:
        sys.exit("Mangler hemmeligheten ADRESSE (Settings → Secrets and variables → Actions).")
    nye = hent_tommedager(finn_adresse(adressetekst))
    if not nye:
        sys.exit("MOVAR ga ingen datoer. Beholder den gamle kalenderen.")

    # Behold passerte tømminger en stund. Alt fra i dag og fremover kommer fra MOVAR,
    # så en flyttet dag forsvinner og den nye kommer inn.
    i_dag = date.today().isoformat()
    grense = (date.today() - timedelta(days=BEHOLD_PASSERTE_DAGER)).isoformat()
    try:
        gamle = json.load(open("tommedager.json", encoding="utf-8"))["dager"]
    except (FileNotFoundError, KeyError, ValueError):
        gamle = {}
    dager = {d: t for d, t in gamle.items() if grense <= d < i_dag}
    dager.update({d: t for d, t in nye.items() if d >= i_dag})

    with open("tommekalender.ics", "w", encoding="utf-8", newline="") as f:
        f.write(lag_ics(dager))
    with open("tommedager.json", "w", encoding="utf-8") as f:
        hentet = datetime.now(ZoneInfo("Europe/Oslo")).isoformat(timespec="minutes")
        json.dump({"hentet": hentet, "dager": dict(sorted(dager.items()))}, f, ensure_ascii=False, indent=1)
    print(f"{len(dager)} tømmedager skrevet.")


if __name__ == "__main__":
    main()
