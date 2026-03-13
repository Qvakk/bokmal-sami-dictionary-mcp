"""Tests for the offline dictionary."""

import pytest
from pathlib import Path

from bokmal_samisk_mcp.dictionary import OfflineDictionary

DICT_DIR = Path(__file__).parent.parent / "dictionaries"
SME_CSV = DICT_DIR / "giellatekno-sme-nob.csv"
SMA_CSV = DICT_DIR / "giellatekno-sma-nob.csv"


@pytest.fixture
def sme_dict():
    return OfflineDictionary(SME_CSV)


@pytest.fixture
def sma_dict():
    return OfflineDictionary(SMA_CSV)


class TestOfflineDictionaryLoad:
    def test_sme_loads(self, sme_dict):
        assert sme_dict.size > 0

    def test_sma_loads(self, sma_dict):
        assert sma_dict.size > 0

    def test_missing_file_raises(self, tmp_path):
        with pytest.raises(FileNotFoundError):
            OfflineDictionary(tmp_path / "nonexistent.csv")


class TestForwardLookup:
    def test_sme_exact(self, sme_dict):
        results = sme_dict.lookup("addit", exact=True)
        assert len(results) >= 1
        assert results[0]["word"] == "addit"
        assert "gi" in results[0]["definition"]

    def test_sma_exact(self, sma_dict):
        results = sma_dict.lookup("aahka", exact=True)
        assert len(results) >= 1
        assert results[0]["word"] == "aahka"
        assert "bestemor" in results[0]["definition"]

    def test_prefix_search(self, sme_dict):
        results = sme_dict.lookup("abst", exact=False)
        assert len(results) >= 1
        for r in results:
            assert r["word"].lower().startswith("abst")

    def test_not_found(self, sme_dict):
        results = sme_dict.lookup("xyznonexistent999", exact=True)
        assert results == []

    def test_case_insensitive(self, sme_dict):
        lower = sme_dict.lookup("addit", exact=True)
        upper = sme_dict.lookup("Addit", exact=True)
        assert lower == upper


class TestReverseLookup:
    def test_bokmal_to_sme(self, sme_dict):
        results = sme_dict.lookup_by_definition("gi")
        assert len(results) >= 1
        # "addit" means "gi"
        words = [r["word"] for r in results]
        assert "addit" in words

    def test_bokmal_to_sma(self, sma_dict):
        results = sma_dict.lookup_by_definition("bestemor")
        assert len(results) >= 1
        words = [r["word"] for r in results]
        assert "aahka" in words

    def test_not_found_reverse(self, sme_dict):
        results = sme_dict.lookup_by_definition("xyznonexistent999")
        assert results == []
