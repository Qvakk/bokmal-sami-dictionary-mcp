"""
Online dictionary client for gtweb.uit.no/webdict.

The Giellatekno webdict is a SvelteKit SPA that loads dictionary data as
gzipped JSON trie structures from /tries/{lang1}-{lang2}.json.gz.

Trie node format: [data, children]
  - data: null or [[pos, translations], ...]
  - children: {char: child_node, ...}
"""

import gzip
import json
import logging
from io import BytesIO

import httpx

logger = logging.getLogger(__name__)

TRIE_URL_TEMPLATE = "https://gtweb.uit.no/webdict/tries/{lang_pair}.json.gz"


class OnlineDictionary:
    """Fetches and searches the Giellatekno trie-based online dictionary."""

    def __init__(self, lang_pair: str) -> None:
        """
        Args:
            lang_pair: e.g. "sme-nob" or "sma-nob"
        """
        self.lang_pair = lang_pair
        self.url = TRIE_URL_TEMPLATE.format(lang_pair=lang_pair)
        self._trie: dict | None = None

    async def _ensure_loaded(self) -> dict:
        if self._trie is not None:
            return self._trie

        logger.info("Downloading online dictionary: %s", self.url)
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.get(self.url)
            resp.raise_for_status()
            raw = resp.content

        # Decompress gzip
        decompressed = gzip.decompress(raw)
        trie: dict = json.loads(decompressed)
        self._trie = trie
        logger.info("Online dictionary loaded: %s", self.lang_pair)
        return trie

    async def lookup(self, word: str) -> list[dict]:
        """Exact lookup in the online trie."""
        trie = await self._ensure_loaded()
        node = self._find_node(trie, word.lower())
        if node is None:
            return []
        return self._extract_data(node, word.lower())

    async def prefix_search(self, prefix: str, *, max_results: int = 30) -> list[dict]:
        """Prefix search in the online trie."""
        trie = await self._ensure_loaded()
        node = self._find_node(trie, prefix.lower())
        if node is None:
            return []

        results: list[dict] = []
        self._collect_prefix(node, prefix.lower(), results, max_results)
        return results

    @staticmethod
    def _find_node(trie: dict | list, key: str):
        """Navigate trie to the node for the given key."""
        node = trie
        for char in key:
            children = node[1] if isinstance(node, list) else node.get("1", {})
            if isinstance(node, list) and len(node) > 1:
                children = node[1]
            elif isinstance(node, dict):
                children = node
            else:
                return None

            if isinstance(children, dict) and char in children:
                node = children[char]
            else:
                return None
        return node

    @staticmethod
    def _extract_data(node, word: str) -> list[dict]:
        """Extract entries from a trie node's data field."""
        if not isinstance(node, list) or node[0] is None:
            return []
        results = []
        for pos, translations in node[0]:
            results.append({
                "word": word,
                "pos": pos,
                "definition": translations if isinstance(translations, str) else ", ".join(translations),
            })
        return results

    def _collect_prefix(
        self, node, current: str, results: list[dict], max_results: int
    ) -> None:
        """Recursively collect all entries under a prefix."""
        if len(results) >= max_results:
            return

        # Collect data at this node
        if isinstance(node, list) and node[0] is not None:
            for pos, translations in node[0]:
                if len(results) >= max_results:
                    return
                defn = translations if isinstance(translations, str) else ", ".join(translations)
                results.append({"word": current, "pos": pos, "definition": defn})

        # Recurse into children
        children = node[1] if isinstance(node, list) and len(node) > 1 else {}
        if isinstance(children, dict):
            for char in sorted(children.keys()):
                if len(results) >= max_results:
                    return
                self._collect_prefix(children[char], current + char, results, max_results)
