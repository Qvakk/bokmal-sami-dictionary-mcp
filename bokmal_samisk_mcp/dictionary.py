"""
Offline dictionary loaded from CSV files.

CSV format per row: samisk_word,part_of_speech,bokmål_definition
Builds both forward (samisk→bokmål) and reverse (bokmål→samisk) indexes.
"""

import csv
from pathlib import Path


class OfflineDictionary:
    """Fast, indexed dictionary from a Giellatekno CSV file."""

    def __init__(self, csv_path: Path) -> None:
        self.csv_path = csv_path
        # Forward index: samisk word (lowercased) → list of (original_word, pos, definition)
        self.forward: dict[str, list[tuple[str, str, str]]] = {}
        # Reverse index: bokmål token (lowercased) → list of (samisk_word, pos, definition)
        self.reverse: dict[str, list[tuple[str, str, str]]] = {}
        self._load()

    def _load(self) -> None:
        if not self.csv_path.exists():
            raise FileNotFoundError(f"Dictionary CSV not found: {self.csv_path}")

        with open(self.csv_path, encoding="utf-8") as f:
            for row in csv.reader(f):
                if len(row) < 3 or not row[0].strip():
                    continue
                word, pos, definition = row[0].strip(), row[1].strip(), row[2].strip()
                key = word.lower()
                entry = (word, pos, definition)
                self.forward.setdefault(key, []).append(entry)

                # Build reverse index on individual tokens in the definition
                for token in self._tokenize(definition):
                    self.reverse.setdefault(token, []).append(entry)

    @staticmethod
    def _tokenize(text: str) -> set[str]:
        """Extract unique lowercase tokens from a definition string."""
        tokens = set()
        for part in text.replace(",", " ").replace(".", " ").replace(";", " ").split():
            cleaned = part.strip("()0123456789 ").lower()
            if len(cleaned) >= 2:
                tokens.add(cleaned)
        return tokens

    def lookup(self, word: str, *, exact: bool = False) -> list[dict]:
        """Look up a Samisk word → Bokmål definitions."""
        key = word.lower().strip()
        if exact:
            return self._format(self.forward.get(key, []))

        # Prefix search
        results = []
        for dict_key, entries in self.forward.items():
            if dict_key.startswith(key):
                results.extend(entries)
        return self._format(results)

    def lookup_by_definition(self, bokmaal_word: str) -> list[dict]:
        """Reverse lookup: Bokmål word → Samisk words."""
        key = bokmaal_word.lower().strip()
        # First try exact token match in reverse index
        if key in self.reverse:
            return self._format(self.reverse[key])
        # Fallback: substring search in definitions (slower)
        results = []
        for entries in self.forward.values():
            for word, pos, definition in entries:
                if key in definition.lower():
                    results.append((word, pos, definition))
        return self._format(results)

    @staticmethod
    def _format(entries: list[tuple[str, str, str]]) -> list[dict]:
        seen = set()
        results = []
        for word, pos, definition in entries:
            ident = (word, pos, definition)
            if ident not in seen:
                seen.add(ident)
                results.append({"word": word, "pos": pos, "definition": definition})
        return results

    @property
    def size(self) -> int:
        return sum(len(v) for v in self.forward.values())
