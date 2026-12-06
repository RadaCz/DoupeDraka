"""Draft privacy policy copy for closed friends playtest (CS + EN). Not legal advice."""

from __future__ import annotations

from .settings import get_settings


def privacy_contact() -> dict[str, str]:
    settings = get_settings()
    label = settings.privacy_contact_label.strip() or "Project maintainer"
    url = settings.privacy_contact_url.strip() or "https://github.com/RadaCz/DoupeDraka/issues"
    return {"label": label, "url": url}


def _locale_en(contact: dict[str, str]) -> dict:
    return {
        "title": "Privacy policy (draft)",
        "updated": "2026-12-06",
        "sections": [
            {
                "heading": "What this is",
                "body": (
                    "Doupě Draka is a solo RPG Telegram Mini App. This draft notice explains, "
                    "in plain language, what we store during the closed friends playtest. "
                    "It is not legal advice."
                ),
            },
            {
                "heading": "What we collect and store",
                "body": (
                    "When you play, the server stores data needed to run the game: your account "
                    "(Telegram-linked identity or a browser username you chose), API session tokens, "
                    "your hero characters (stats, inventory, location, quests, journal events, combat state), "
                    "and lightweight first-party analytics events tied to gameplay (no third-party ad trackers). "
                    "Telegram provides your Mini App sign-in through signed initData; we store the Telegram user id "
                    "when you authenticate that way."
                ),
            },
            {
                "heading": "Lite vs paid narration",
                "body": (
                    "Lite mode uses the built-in offline storyteller and is free. "
                    "Normal (and higher) narration tiers may charge in-game narrator credits when an external "
                    "AI provider is configured — this closed beta build may restrict tiers to Lite only. "
                    "This notice does not change billing rules; it only describes that credit balance and "
                    "usage history can be stored on your account."
                ),
            },
            {
                "heading": "What we do not do (playtest)",
                "body": (
                    "We do not sell your data. We do not use third-party advertising analytics in the Mini App. "
                    "Payment processing for credit top-ups is not enabled in this playtest build."
                ),
            },
            {
                "heading": "How long we keep data",
                "body": (
                    "Playtest saves remain until you delete them or ask for removal. "
                    "Session tokens expire when rotated. Idempotency receipts for game turns expire after about 24 hours."
                ),
            },
            {
                "heading": "Your choices — delete game data",
                "body": (
                    "In Settings → Privacy & data you can open this policy and delete heroes: "
                    "delete the active character, or wipe all characters on your account. "
                    "That removes the character save, journal, and related turn records we store for those heroes."
                ),
            },
            {
                "heading": "Full account wipe (contact)",
                "body": (
                    "To remove Telegram linkage, sign-in tokens, narrator credit ledger history, or anything left "
                    "after in-app deletion, contact the operator using the link below with your Telegram @username "
                    "or browser account name. We will delete or anonymize what we reasonably can for the playtest."
                ),
            },
            {
                "heading": "Contact",
                "body": f"Operator contact: {contact['label']} — {contact['url']}",
            },
        ],
    }


def _locale_cs(contact: dict[str, str]) -> dict:
    return {
        "title": "Zásady ochrany soukromí (návrh)",
        "updated": "2026-12-06",
        "sections": [
            {
                "heading": "Co to je",
                "body": (
                    "Doupě Draka je sólo RPG v Telegram Mini App. Tento návrh vysvětluje lidsky, "
                    "co ukládáme během uzavřeného playtestu pro kamarády. Není to právní poradenství."
                ),
            },
            {
                "heading": "Co sbíráme a ukládáme",
                "body": (
                    "Pro chod hry server ukládá: účet (identita přes Telegram nebo uživatelské jméno v prohlížeči), "
                    "přihlašovací tokeny API, postavy (statistiky, inventář, lokace, questy, deník, boj), "
                    "a lehkou interní analytiku vázanou na hru (bez reklamních trackerů třetích stran). "
                    "Telegram poskytuje přihlášení do Mini App přes podepsaná initData; při tom ukládáme Telegram user id."
                ),
            },
            {
                "heading": "Lite vs placená narace",
                "body": (
                    "Režim Lite používá vestavěného offline vypravěče zdarma. "
                    "Normal a vyšší úrovně mohou účtovat kredity vypravěče, když je nastaven externí AI provider — "
                    "v této closed betě může být aktivní jen Lite. Tento text nemění billing pravidla; "
                    "pouze popisuje, že zůstatek kreditů a historie může být uložena u účtu."
                ),
            },
            {
                "heading": "Co neděláme (playtest)",
                "body": (
                    "Neprodáváme tvá data. Nepoužíváme reklamní analytiku třetích stran v Mini App. "
                    "Platby za dobíjení kreditů nejsou v tomto playtest buildu aktivní."
                ),
            },
            {
                "heading": "Jak dlouho data držíme",
                "body": (
                    "Uložené hry zůstávají, dokud je nesmažeš nebo nepožádáš o odstranění. "
                    "Tokeny se rotují. Idempotentní záznamy tahů expirují zhruba po 24 hodinách."
                ),
            },
            {
                "heading": "Tvoje volba — smazání herních dat",
                "body": (
                    "V Nastavení → Soukromí a data otevřeš tyto zásady a smažeš hrdiny: "
                    "aktivní postavu, nebo všechny postavy na účtu. "
                    "Tím se odstraní uložená hra, deník a související záznamy tahů pro tyto postavy."
                ),
            },
            {
                "heading": "Úplné smazání účtu (kontakt)",
                "body": (
                    "Pro odstranění propojení Telegramu, přihlašovacích tokenů, historie kreditů vypravěče "
                    "nebo zbytků po smazání v aplikaci kontaktuj provozovatele odkazem níže "
                    "s Telegram @username nebo jménem browser účtu. U playtestu smažeme nebo anonymizujeme, co rozumně jde."
                ),
            },
            {
                "heading": "Kontakt",
                "body": f"Kontakt na provozovatele: {contact['label']} — {contact['url']}",
            },
        ],
    }


def privacy_policy_payload() -> dict:
    contact = privacy_contact()
    return {
        "draft": True,
        "audience": "closed_friends_playtest",
        "contact": contact,
        "locales": {
            "en": _locale_en(contact),
            "cs": _locale_cs(contact),
        },
    }