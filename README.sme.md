# Bokmål-Samisk MCP Válljeheapmi

MCP válljeheapmi sátnegirjjema ovttas geažes gulahallanmii davvi- ja lullasámegiela gaskaväldi (davvi- / nordsamisk ja lulla-samisk), offline- ja online-sátnegirji hálddašeamis ja giella-máhttu reaidduin.

## Raska Bidjjan

```bash
# Installerit uv jus e leat
# https://docs.astral.sh/uv/getting-started/installation/

# Fletti ja chohkket
git clone https://github.com/yourusername/bokmal-samisk-mcp.git
cd bokmal-samisk-mcp
uv run bokmal-samisk-mcp
```

Dat lea buot. Server álga `http://localhost:8000/mcp` addra streamable-http geažes badjel.

### Vai pip reaidduin

```bash
pip install -e .
bokmal-samisk-mcp
```

## Reaiddut

| Reaidu | Čilggadeapmi |
|--------|-------------|
| `lookup_samisk_to_bokmal` | Sámegiella sátni → Bokmål mearkkašumit (offline CSV) |
| `lookup_bokmal_to_samisk` | Bokmål sátni → Samisk jorgalussan (offline CSV) |
| `lookup_online` | Dievva hárjeheapmi gtweb.uit.no trie dáhtun |
| `generate_vocabulary_quiz` | Sátnegirjje sátniid gažaldaga |
| `assess_proficiency` | CEFR máhttu gažaldaga geažes skoaran |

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

Oažžu dievva [Giellatekno Webdict](https://gtweb.uit.no/webdict/) trie dáhtu mainnašeamos jorgalussan.

```json
{
  "word": "giella",
  "language": "sme",
  "exact": false
}
```

### generate_vocabulary_quiz + assess_proficiency

Dás guokte reaidu barget LLM ealáhusain interaktiivva giellabargguid:

1. Bállet `generate_vocabulary_quiz` → oažžu gažaldagat sadjanvástagiin
2. LLM čeali gažaldagat geažes, deavvi vástagat
3. Bállet `assess_proficiency` skoaran ašadahkamii → oažžu CEFR dássi + gudejagi

```json
// Vahkka 1: Generalerit gažaldaga
{ "language": "sme", "num_questions": 10, "direction": "samisk_to_bokmal" }

// Vahkka 3: Deavvi skoaran maŋŋel 
{ "correct_answers": 7, "total_questions": 10, "user_notes": "váivilii verbaid" }
```

## Gielat

| Koda | Giella | Sátnegirje sirkkot |
|------|--------|-------------------|
| `sme` | Davvi-samisk (nordsamisk) | ~42,000 |
| `sma` | Lulla-samisk (sørsamisk) | ~12,000 |

## Arkitektur

```
bokmal_samisk_mcp/
├── server.py       # FastMCP válljeheapmi buot reaidduin
├── dictionary.py   # Offline CSV sátnegirji ovttageažes + maŋŋel index
└── online.py       # Online trie-based hárjeheapmi gtweb.uit.no gažes
```

**Offline**: CSV fiillat Giellatekno gažes loadejuvvojit ovttageažes (samisk→bokmål) ja maŋŋel (bokmål→samisk) indexiin čeakcu ašadahkamii.
