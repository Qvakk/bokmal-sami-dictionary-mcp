# Bokmål-Samisk MCP Vaaladije

MCP vaaladije baakoegærjeste ovtasradtjem gulahtालmaide davvasa- ja lullasa gieleste (davvasa- / nordsamisk ja lulla-samisk), offline- ja online-baakoegærje haalohkejidie ja giele-maahte dïrrgidie.

## Laahkesne Budtiehpie

```bash
# Haalohkejedh uv jus etni leat daajrom
# https://docs.astral.sh/uv/getting-started/installation/

# Rïektedh ja vuajedh
git clone https://github.com/yourusername/bokmal-samisk-mcp.git
cd bokmal-samisk-mcp
uv run bokmal-samisk-mcp
```

Daate lea buerebe. Servere aalkobiehtsja `http://localhost:8000/mcp` aejnjengine streamable-http raajemen.

### Vai pip dïrrgidie

```bash
pip install -e .
bokmal-samisk-mcp
```

## Dïrrget

| Dïrrge | Åtjibelohkehtimmie |
|--------|-------------|
| `lookup_samisk_to_bokmal` | Samisk baakoedubpie → Bokmål duaptsiem (offline CSV) |
| `lookup_bokmal_to_samisk` | Bokmål baakoedubpie → Samisk jarkoestimmieh (offline CSV) |
| `lookup_online` | Ipmie jarkoestimmie gtweb.uit.no trie dapthede |
| `generate_vocabulary_quiz` | Baakoegærje baakoedubpieh darjoestimmie |
| `assess_proficiency` | CEFR maahtoem darjoestimmie jeakta skoareste |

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

Vangoehtidh ipmie [Giellatekno Webdict](https://gtweb.uit.no/webdict/) trie dapthede æmtegohte jarkoestimmiej.

```json
{
  "word": "giella",
  "language": "sme",
  "exact": false
}
```

### generate_vocabulary_quiz + assess_proficiency

Dïhte guakta dirrge barhkoejieh LLM aajtjelimmiej saereldihkeste giele-barkhoejidie:

1. Gasjedh `generate_vocabulary_quiz` → vangoehtidh darjoestimmieh saajnatjelvistimmieh
2. LLM åtjibelohkehte darjoestimmieh jeakta, deavvedh saajnatjelvistimmieh
3. Gasjedh `assess_proficiency` skoareste tjadtjamij → vangoehtidh CEFR dässie + gujekieh

```json
// Vahkka 1: Darjoestimmie
{ "language": "sme", "num_questions": 10, "direction": "samisk_to_bokmal" }

// Vahkka 3: Deavvedh skoareste maŋa 
{ "correct_answers": 7, "total_questions": 10, "user_notes": "vaivilii verbejih" }
```

## Gielah

| Koda | Giela | Baakoegærje sirkkot |
|------|--------|-------------------|
| `sme` | Davvasa-samisk (nordsamisk) | ~42,000 |
| `sma` | Lulla-samisk (sørsamisk) | ~12,000 |

## Arkitekture

```
bokmal_samisk_mcp/
├── server.py       # FastMCP vaaladije buaktu dirrgidie
├── dictionary.py   # Offline CSV baakoegærje maahte + maŋa index
└── online.py       # Online trie-based jarkoestimmie gtweb.uit.no sijste
```

**Offline**: CSV fiollah Giellatekno raajeste loadehpoeji maahte (samisk→bokmål) ja maŋa (bokmål→samisk) indexijen tjadtja aalkobudtijste.
