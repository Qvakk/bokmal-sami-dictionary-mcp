"""
MCP server — Bokmål ↔ Samisk dictionary with offline/online lookup and proficiency tools.

Uses FastMCP with streamable-http transport for modern MCP integration.
"""

import logging
import os
import random
from pathlib import Path

from mcp.server.fastmcp import FastMCP

from bokmal_samisk_mcp.dictionary import OfflineDictionary
from bokmal_samisk_mcp.online import OnlineDictionary

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
logger = logging.getLogger(__name__)

DICT_DIR = Path(__file__).parent.parent / "dictionaries"

# --- Dictionaries (lazy-loaded) ---

_offline: dict[str, OfflineDictionary] = {}
_online: dict[str, OnlineDictionary] = {}


def _get_offline(lang: str) -> OfflineDictionary:
    """Get (or lazily load) offline dictionary for 'sme' or 'sma'."""
    if lang not in _offline:
        csv_file = DICT_DIR / f"giellatekno-{lang}-nob.csv"
        _offline[lang] = OfflineDictionary(csv_file)
        logger.info("Loaded offline %s dictionary (%d entries)", lang, _offline[lang].size)
    return _offline[lang]


def _get_online(lang: str) -> OnlineDictionary:
    """Get online dictionary client for 'sme' or 'sma'."""
    if lang not in _online:
        _online[lang] = OnlineDictionary(f"{lang}-nob")
    return _online[lang]


# --- MCP Server ---

mcp = FastMCP(
    "Bokmål-Samisk Ordbok",
    host=os.environ.get("MCP_HOST", "127.0.0.1"),
    port=int(os.environ.get("MCP_PORT", "8000")),
    instructions=(
        "Dictionary server for translating between Norwegian Bokmål and Samisk languages "
        "(North Samisk / Nordsamisk and South Samisk / Sørsamisk). "
        "Has offline CSV dictionaries and online lookup via gtweb.uit.no. "
        "Also provides proficiency assessment and vocabulary quiz generation."
    ),
)


# ── Offline dictionary tools ────────────────────────────────────────────────


@mcp.tool()
def lookup_samisk_to_bokmal(
    word: str,
    language: str = "sme",
    exact: bool = False,
) -> dict:
    """Look up a Samisk word and get its Bokmål translation (offline dictionary).

    Args:
        word: The Samisk word to look up.
        language: "sme" for North Samisk (nordsamisk) or "sma" for South Samisk (sørsamisk).
        exact: If true, only return exact matches. Otherwise prefix search.
    """
    if language not in ("sme", "sma"):
        return {"error": "language must be 'sme' (North Samisk) or 'sma' (South Samisk)"}

    d = _get_offline(language)
    results = d.lookup(word, exact=exact)
    lang_name = "North Samisk" if language == "sme" else "South Samisk"

    return {
        "query": word,
        "direction": f"{lang_name} → Bokmål",
        "source": "offline",
        "found": len(results) > 0,
        "count": len(results),
        "results": results[:50],
    }


@mcp.tool()
def lookup_bokmal_to_samisk(
    word: str,
    language: str = "sme",
) -> dict:
    """Look up a Bokmål word and find matching Samisk translations (offline dictionary).

    Args:
        word: The Norwegian Bokmål word to translate.
        language: "sme" for North Samisk (nordsamisk) or "sma" for South Samisk (sørsamisk).
    """
    if language not in ("sme", "sma"):
        return {"error": "language must be 'sme' (North Samisk) or 'sma' (South Samisk)"}

    d = _get_offline(language)
    results = d.lookup_by_definition(word)
    lang_name = "North Samisk" if language == "sme" else "South Samisk"

    return {
        "query": word,
        "direction": f"Bokmål → {lang_name}",
        "source": "offline",
        "found": len(results) > 0,
        "count": len(results),
        "results": results[:50],
    }


# ── Online dictionary tools ─────────────────────────────────────────────────


@mcp.tool()
async def lookup_online(
    word: str,
    language: str = "sme",
    exact: bool = True,
) -> dict:
    """Look up a Samisk word in the live Giellatekno online dictionary (gtweb.uit.no).

    Use this when you need the most up-to-date translations or when the offline
    dictionary doesn't have the word.

    Args:
        word: The Samisk word to look up.
        language: "sme" for North Samisk or "sma" for South Samisk.
        exact: If true, exact match. If false, prefix search (may return many results).
    """
    if language not in ("sme", "sma"):
        return {"error": "language must be 'sme' or 'sma'"}

    client = _get_online(language)
    try:
        if exact:
            results = await client.lookup(word)
        else:
            results = await client.prefix_search(word)
    except Exception as exc:
        return {"error": f"Online lookup failed: {exc}", "url": client.url}

    lang_name = "North Samisk" if language == "sme" else "South Samisk"
    return {
        "query": word,
        "direction": f"{lang_name} → Bokmål (online)",
        "source": "online",
        "dictionary_url": f"https://gtweb.uit.no/webdict/{language}-nob/",
        "found": len(results) > 0,
        "count": len(results),
        "results": results[:50],
    }


# ── Proficiency & quiz tools ────────────────────────────────────────────────


@mcp.tool()
def generate_vocabulary_quiz(
    language: str = "sme",
    num_questions: int = 10,
    direction: str = "samisk_to_bokmal",
) -> dict:
    """Generate a vocabulary quiz from the dictionary for proficiency testing.

    The LLM can present these questions to the user, evaluate answers,
    then call assess_proficiency with the results.

    Args:
        language: "sme" for North Samisk or "sma" for South Samisk.
        num_questions: Number of quiz questions to generate (max 30).
        direction: "samisk_to_bokmal" or "bokmal_to_samisk".
    """
    if language not in ("sme", "sma"):
        return {"error": "language must be 'sme' or 'sma'"}

    num_questions = min(max(1, num_questions), 30)
    d = _get_offline(language)

    # Sample random entries
    all_keys = list(d.forward.keys())
    if len(all_keys) == 0:
        return {"error": "Dictionary is empty"}

    sample_keys = random.sample(all_keys, min(num_questions, len(all_keys)))
    questions = []

    for key in sample_keys:
        entries = d.forward[key]
        entry = entries[0]  # Take first definition
        word, pos, definition = entry

        if direction == "samisk_to_bokmal":
            questions.append({
                "question": f"What does '{word}' ({pos}) mean in Bokmål?",
                "samisk_word": word,
                "pos": pos,
                "correct_answer": definition,
            })
        else:
            questions.append({
                "question": f"How do you say '{definition}' in Samisk?",
                "bokmal_word": definition,
                "pos": pos,
                "correct_answer": word,
            })

    lang_name = "North Samisk" if language == "sme" else "South Samisk"
    return {
        "language": lang_name,
        "direction": direction,
        "num_questions": len(questions),
        "questions": questions,
        "instructions": (
            "Present each question to the user. After they answer all questions, "
            "evaluate their answers and call 'assess_proficiency' with the score."
        ),
    }


@mcp.tool()
def assess_proficiency(
    correct_answers: int,
    total_questions: int,
    language: str = "sme",
    user_notes: str = "",
) -> dict:
    """Assess language proficiency level based on quiz or test results.

    Call this after evaluating a user's translation answers.

    Args:
        correct_answers: Number of correct answers.
        total_questions: Total number of questions asked.
        language: "sme" or "sma" — the language being assessed.
        user_notes: Optional notes about areas of difficulty or strength.
    """
    if total_questions <= 0:
        return {"error": "total_questions must be greater than 0"}
    if correct_answers < 0 or correct_answers > total_questions:
        return {"error": "correct_answers must be between 0 and total_questions"}

    pct = (correct_answers / total_questions) * 100

    if pct >= 90:
        level, cefr = "Advanced", "B2-C1"
        desc = "Fluent understanding and usage for most purposes"
    elif pct >= 75:
        level, cefr = "Intermediate", "B1"
        desc = "Can understand and produce most language structures fairly easily"
    elif pct >= 60:
        level, cefr = "Elementary", "A2"
        desc = "Can handle simple, routine tasks and basic communication"
    elif pct >= 40:
        level, cefr = "Beginner", "A1"
        desc = "Can understand basic words and simple phrases"
    else:
        level, cefr = "Novice", "Below A1"
        desc = "Still learning fundamental vocabulary"

    recs = _get_recommendations(level, user_notes)
    lang_name = "North Samisk" if language == "sme" else "South Samisk"

    return {
        "language": lang_name,
        "score": f"{correct_answers}/{total_questions}",
        "percentage": round(pct, 1),
        "proficiency_level": level,
        "cefr_estimate": cefr,
        "description": desc,
        "recommendations": recs,
    }


def _get_recommendations(level: str, notes: str) -> list[str]:
    recs = {
        "Novice": [
            "Start with the 100 most common words",
            "Practice basic greetings and numbers",
            "Use the offline dictionary tool to explore word families",
        ],
        "Beginner": [
            "Build vocabulary to 500+ words",
            "Learn verb conjugation basics",
            "Use the quiz tool regularly for spaced repetition",
        ],
        "Elementary": [
            "Expand vocabulary to 1500+ words",
            "Read simple texts with the dictionary as support",
            "Practice both directions: Bokmål→Samisk and Samisk→Bokmål",
        ],
        "Intermediate": [
            "Focus on idioms and contextual usage",
            "Practice with authentic texts and media",
            "Use the online dictionary for up-to-date translations",
        ],
        "Advanced": [
            "Explore specialized/technical vocabulary",
            "Engage with literature and formal writing",
            "Consider conversation practice with native speakers",
        ],
    }
    result = recs.get(level, [])
    if notes:
        result.append(f"User focus area: {notes}")
    return result


# ── Entry point ──────────────────────────────────────────────────────────────


def main():
    """Run the MCP server with streamable-http transport."""
    mcp.run(transport="streamable-http")


if __name__ == "__main__":
    main()
