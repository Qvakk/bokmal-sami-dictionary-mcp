# Bokmål-Samisk MCP Server

MCP server for translating between Norwegian Bokmål and Samisk languages (North Samisk / nordsamisk and South Samisk / sørsamisk), with offline + online dictionary lookup.

## Quick Start

```bash

# Clone and run
git clone https://github.com/qvakk/bokmal-samisk-mcp.git
cd bokmal-samisk-mcp
uv run bokmal-samisk-mcp
```

That's it. The server starts on `http://localhost:8000/mcp` with streamable-http transport.

### Or with pip

```bash
pip install -e .
bokmal-samisk-mcp
```

### Or with Docker

```bash
docker build -t bokmal-samisk-mcp .
docker run -p 8000:8000 bokmal-samisk-mcp
```

## Tools

| Tool | Description |
|------|-------------|
| `lookup_samisk_to_bokmal` | Samisk word → Bokmål definition (offline CSV) |
| `lookup_bokmal_to_samisk` | Bokmål word → Samisk translations (offline CSV) |
| `lookup_online` | Live lookup via gtweb.uit.no trie data |
| `generate_vocabulary_quiz` | Generate quiz questions from dictionary |
| `assess_proficiency` | Assess CEFR proficiency level from quiz score |

### lookup_samisk_to_bokmal

```json
{
  "word": "giella",
  "language": "sme",
  "exact": true
}
```

### lookup_bokmal_to_samisk

```json
{
  "word": "bestemor",
  "language": "sma"
}
```

### lookup_online

Fetches the live [Giellatekno Webdict](https://gtweb.uit.no/webdict/) trie data for the most up-to-date translations.

```json
{
  "word": "giella",
  "language": "sme",
  "exact": false
}
```

## Languages

| Code | Language | Dictionary entries |
|------|----------|-------------------|
| `sme` | North Samisk (nordsamisk) | ~42,000 |
| `sma` | South Samisk (sørsamisk) | ~12,000 |

## Architecture

```
bokmal_samisk_mcp/
├── server.py       # FastMCP server with all tool definitions
├── dictionary.py   # Offline CSV dictionary with forward + reverse indexes
└── online.py       # Online trie-based lookup from gtweb.uit.no
```

**Offline**: CSV files from Giellatekno loaded into forward (samisk→bokmål) and reverse (bokmål→samisk) indexes on first use.

**Online**: Downloads gzipped JSON trie from `https://gtweb.uit.no/webdict/tries/{lang}-nob.json.gz` and caches in memory. Same data the webdict SPA uses.

## Development

```bash
# Install dev dependencies
uv sync --extra dev

# Run tests (offline only)
uv run pytest tests/test_dictionary.py tests/test_tools.py -v

# Run all tests including online (requires network)
uv run pytest tests/ -v

# Lint
uv run ruff check .
```

## Online Dictionaries

- North Samisk ↔ Bokmål: https://gtweb.uit.no/webdict/sme-nob/
- South Samisk ↔ Bokmål: https://gtweb.uit.no/webdict/sma-nob/

Dictionary data from [Giellatekno](https://giellatekno.uit.no/) at UiT The Arctic University of Norway.

## License

MIT
