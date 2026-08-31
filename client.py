import json
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")

_CONTENT: dict[str, dict[str, dict]] = {
    "linkedin": {
        "tilbud": {
            "overskrift": "Spar tid. Få mere gjort.",
            "tekst": (
                "Hos {virksomhed} ved vi, at din tid er din mest værdifulde ressource.\n\n"
                "Derfor har vi lanceret {produkt} — designet til {målgruppe} der vil have "
                "resultater uden at bruge timer på det.\n\n"
                "📌 {fordel_1}\n"
                "📌 {fordel_2}\n"
                "📌 {fordel_3}\n\n"
                "Prøv det selv → {cta}"
            ),
        },
        "event": {
            "overskrift": "Vi er klar. Er du?",
            "tekst": (
                "{virksomhed} inviterer {målgruppe} til {produkt}.\n\n"
                "Hvad får du ud af det?\n"
                "✅ {fordel_1}\n"
                "✅ {fordel_2}\n"
                "✅ {fordel_3}\n\n"
                "Tilmeld dig nu → {cta}"
            ),
        },
    },
    "email": {
        "tilbud": {
            "subject":   "Ny løsning til {målgruppe} fra {virksomhed}",
            "preheader": "{fordel_1} — uden besvær",
            "body": (
                "Hej {fornavn},\n\n"
                "Vi har bygget {produkt} specifikt til {målgruppe}.\n\n"
                "Det betyder:\n"
                "→ {fordel_1}\n"
                "→ {fordel_2}\n"
                "→ {fordel_3}\n\n"
                "Det tager under 5 minutter at komme i gang.\n\n"
                "{cta}\n\n"
                "Med venlig hilsen,\n{virksomhed}"
            ),
        },
        "event": {
            "subject":   "Du er inviteret — {produkt}",
            "preheader": "Kun få pladser tilbage",
            "body": (
                "Hej {fornavn},\n\n"
                "{virksomhed} afholder {produkt} for {målgruppe}.\n\n"
                "Du vil gå derfra med:\n"
                "→ {fordel_1}\n"
                "→ {fordel_2}\n"
                "→ {fordel_3}\n\n"
                "Sikr din plads her → {cta}\n\n"
                "Med venlig hilsen,\n{virksomhed}"
            ),
        },
    },
    "instagram": {
        "tilbud": {
            "caption": (
                "{fordel_1} ✨\n\n"
                "Vi har bygget {produkt} til {målgruppe} — og det virker.\n\n"
                "Læs mere i bio 👆\n\n"
                "#produktivitet #vækst #iværksætter #danskevirksomheder #automatisering"
            ),
        },
        "event": {
            "caption": (
                "Kom med til {produkt} 🎯\n\n"
                "{fordel_1}. {fordel_2}.\n\n"
                "Tilmeld dig via link i bio 👆\n\n"
                "#event #netværk #danskevirksomheder #iværksætter"
            ),
        },
    },
}


def _parse_fields(prompt: str) -> dict[str, str]:
    fields: dict[str, str] = {}
    for line in prompt.split("\n"):
        if ":" in line:
            key, _, val = line.partition(":")
            fields[key.strip().lower()] = val.strip()
    return fields


def _local(fields: dict[str, str]) -> dict:
    kanal         = fields.get("kanal", "linkedin")
    kampagne_type = fields.get("type", "tilbud")
    if kanal not in _CONTENT:
        raise ValueError(f"Ukendt kanal: {kanal!r}")
    if kampagne_type not in _CONTENT[kanal]:
        raise ValueError(f"Ukendt kampagnetype {kampagne_type!r} for kanal {kanal!r}")

    ctx = {
        "virksomhed": fields.get("virksomhed", ""),
        "produkt":    fields.get("produkt", ""),
        "målgruppe":  fields.get("målgruppe", ""),
        "cta":        fields.get("cta", ""),
        "fornavn":    "dig",
        "fordel_1":   fields.get("fordel_1", ""),
        "fordel_2":   fields.get("fordel_2", ""),
        "fordel_3":   fields.get("fordel_3", ""),
    }
    template = _CONTENT[kanal][kampagne_type]
    return {k: v.format(**ctx) for k, v in template.items()}


def _validate_schema(kanal: str, kampagne_type: str, result: dict) -> None:
    expected_keys = _CONTENT.get(kanal, {}).get(kampagne_type, {}).keys()
    for key in expected_keys:
        if not isinstance(result.get(key), str):
            raise ValueError(f"AI-svar mangler eller har forkert type for felt: {key!r}")


def complete(prompt: str, model: str = "gpt-4o") -> dict:
    api_key = os.environ.get("OPENAI_API_KEY")
    fields = _parse_fields(prompt)

    if api_key:
        import openai
        client = openai.OpenAI(api_key=api_key)
        try:
            response = client.chat.completions.create(
                model=model,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": "Du svarer altid i JSON."},
                    {"role": "user",   "content": prompt},
                ],
                temperature=0.4,
            )
            result = json.loads(response.choices[0].message.content)
            _validate_schema(fields.get("kanal", "linkedin"), fields.get("type", "tilbud"), result)
            return result
        except (openai.OpenAIError, json.JSONDecodeError, ValueError, TypeError) as e:
            print(f"  [AI-kald fejlede ({e.__class__.__name__}), falder tilbage til lokale skabeloner]")

    return _local(fields)
