"""Tests for the online dictionary client."""

import pytest
from bokmal_samisk_mcp.online import OnlineDictionary


class TestOnlineDictionary:
    @pytest.mark.asyncio
    async def test_sme_nob_lookup(self):
        """Integration test — requires network. Skip in CI with: pytest -m 'not network'"""
        client = OnlineDictionary("sme-nob")
        results = await client.lookup("giella")
        # Should find "giella" = language/tongue
        assert len(results) >= 1
        assert results[0]["word"] == "giella"

    @pytest.mark.asyncio
    async def test_sma_nob_lookup(self):
        client = OnlineDictionary("sma-nob")
        results = await client.prefix_search("aahk", max_results=5)
        assert len(results) >= 1

    @pytest.mark.asyncio
    async def test_not_found(self):
        client = OnlineDictionary("sme-nob")
        results = await client.lookup("xyznonexistent999")
        assert results == []
