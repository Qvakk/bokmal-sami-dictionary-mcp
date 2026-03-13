"""Tests for MCP tool functions."""

import pytest
from unittest.mock import patch

from bokmal_samisk_mcp.server import (
    lookup_samisk_to_bokmal,
    lookup_bokmal_to_samisk,
    generate_vocabulary_quiz,
    assess_proficiency,
)


class TestLookupSamiskToBokmal:
    def test_sme_lookup(self):
        result = lookup_samisk_to_bokmal("addit", language="sme", exact=True)
        assert result["found"] is True
        assert result["direction"] == "North Samisk → Bokmål"
        assert result["source"] == "offline"

    def test_sma_lookup(self):
        result = lookup_samisk_to_bokmal("aahka", language="sma", exact=True)
        assert result["found"] is True
        assert result["direction"] == "South Samisk → Bokmål"

    def test_invalid_language(self):
        result = lookup_samisk_to_bokmal("test", language="xyz")
        assert "error" in result


class TestLookupBokmalToSamisk:
    def test_sme_reverse(self):
        result = lookup_bokmal_to_samisk("gi", language="sme")
        assert result["found"] is True
        words = [r["word"] for r in result["results"]]
        assert "addit" in words

    def test_sma_reverse(self):
        result = lookup_bokmal_to_samisk("bestemor", language="sma")
        assert result["found"] is True
        words = [r["word"] for r in result["results"]]
        assert "aahka" in words


class TestVocabularyQuiz:
    def test_generates_questions(self):
        result = generate_vocabulary_quiz(language="sme", num_questions=5)
        assert "questions" in result
        assert len(result["questions"]) == 5

    def test_both_directions(self):
        q1 = generate_vocabulary_quiz(direction="samisk_to_bokmal", num_questions=3)
        q2 = generate_vocabulary_quiz(direction="bokmal_to_samisk", num_questions=3)
        assert "samisk_word" in q1["questions"][0]
        assert "bokmal_word" in q2["questions"][0]

    def test_cap_at_30(self):
        result = generate_vocabulary_quiz(num_questions=100)
        assert result["num_questions"] <= 30


class TestAssessProficiency:
    @pytest.mark.parametrize(
        "correct,total,expected_level",
        [
            (95, 100, "Advanced"),
            (80, 100, "Intermediate"),
            (65, 100, "Elementary"),
            (45, 100, "Beginner"),
            (20, 100, "Novice"),
        ],
    )
    def test_levels(self, correct, total, expected_level):
        result = assess_proficiency(correct, total)
        assert result["proficiency_level"] == expected_level

    def test_zero_total_error(self):
        result = assess_proficiency(0, 0)
        assert "error" in result

    def test_invalid_correct_error(self):
        result = assess_proficiency(15, 10)
        assert "error" in result

    def test_user_notes_included(self):
        result = assess_proficiency(50, 100, user_notes="verbs are hard")
        assert any("verbs are hard" in r for r in result["recommendations"])

    def test_cefr_present(self):
        result = assess_proficiency(90, 100)
        assert "cefr_estimate" in result
        assert result["cefr_estimate"] == "B2-C1"
