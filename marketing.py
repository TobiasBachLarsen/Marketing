import time
from concurrent.futures import ThreadPoolExecutor

from client import complete

KAMPAGNE = {
    "virksomhed": "Lysbro",
    "produkt":    "Lysbro Pro — videomøder til professionelle teams",
    "målgruppe":  "danske virksomheder med distribuerede teams",
    "type":       "tilbud",
    "fordele": [
        "Opsæt møder på under 30 sekunder",
        "Ingen softwareinstallation — kør direkte i browseren",
        "Fuld GDPR-compliance med dansk datalagring",
    ],
    "cta": "lysbro.dk/pro",
}

KANALER = ["linkedin", "email", "instagram"]

SEP  = "─" * 64
DSEP = "═" * 64


def byg_prompt(kanal: str) -> str:
    fordele = "\n".join(
        f"fordel_{i+1}: {f}" for i, f in enumerate(KAMPAGNE["fordele"])
    )
    return (
        f"kanal: {kanal}\n"
        f"type: {KAMPAGNE['type']}\n"
        f"virksomhed: {KAMPAGNE['virksomhed']}\n"
        f"produkt: {KAMPAGNE['produkt']}\n"
        f"målgruppe: {KAMPAGNE['målgruppe']}\n"
        f"cta: {KAMPAGNE['cta']}\n"
        f"{fordele}\n\n"
        f"Generer markedsføringsindhold til {kanal} på dansk. Returner JSON."
    )


def udskriv(kanal: str, indhold: dict) -> None:
    print(f"\n{SEP}")
    print(f"  {kanal.upper()}")
    print(SEP)
    time.sleep(0.4)
    for felt, tekst in indhold.items():
        print(f"\n  [{felt.capitalize()}]")
        for linje in tekst.split("\n"):
            print(f"  {linje}")


def run() -> None:
    print(f"\n{DSEP}")
    print(f"  Kampagne: {KAMPAGNE['produkt']}")
    print(f"  Målgruppe: {KAMPAGNE['målgruppe']}")
    print(f"  Kanaler: {', '.join(KANALER)}")
    print(DSEP)
    print(f"\n  Genererer indhold", end="", flush=True)

    with ThreadPoolExecutor(max_workers=len(KANALER)) as executor:
        futures = {kanal: executor.submit(complete, byg_prompt(kanal)) for kanal in KANALER}
        resultater = {kanal: future.result() for kanal, future in futures.items()}

    print(f" ✓\n")

    for kanal in KANALER:
        udskriv(kanal, resultater[kanal])

    print(f"\n{DSEP}")
    print(f"  {len(KANALER)} kanaler klar til publicering")
    print(DSEP + "\n")


if __name__ == "__main__":
    run()
