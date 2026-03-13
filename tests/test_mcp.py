"""Test the MCP server endpoints."""
import httpx
import json

HEADERS = {'Accept': 'application/json, text/event-stream'}

# Initialize MCP connection
init_req = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {
        "protocolVersion": "2025-03-26",
        "capabilities": {},
        "clientInfo": {"name": "test-client", "version": "1.0"}
    }
}

print("=== Initializing MCP Server ===")
r = httpx.post('http://localhost:9000/mcp', json=init_req, headers=HEADERS)
print(f"Status: {r.status_code}")
init_data = json.loads(r.text.split('\n')[1].replace('data: ', ''))
print(f"Server: {init_data['result']['serverInfo']['name']}")
print(f"Tools available: {init_data['result']['capabilities']['tools']}")

# List tools
list_tools_req = {
    "jsonrpc": "2.0",
    "id": 2,
    "method": "tools/list",
    "params": {}
}

print("\n=== Listing Tools ===")
r2 = httpx.post('http://localhost:9000/mcp', json=list_tools_req, headers=HEADERS)
tools_data = json.loads(r2.text.split('\n')[1].replace('data: ', ''))
tools = tools_data['result']['tools']
for tool in tools:
    print(f"  • {tool['name']}: {tool['description'][:60]}...")

# Test a tool: lookup_samisk_to_bokmal
lookup_req = {
    "jsonrpc": "2.0",
    "id": 3,
    "method": "tools/call",
    "params": {
        "name": "lookup_samisk_to_bokmal",
        "arguments": {
            "word": "addit",
            "language": "sme",
            "exact": True
        }
    }
}

print("\n=== Testing Tool: lookup_samisk_to_bokmal ===")
print("Query: 'addit' (North Samisk)")
r3 = httpx.post('http://localhost:9000/mcp', json=lookup_req, headers=HEADERS)
result_data = json.loads(r3.text.split('\n')[1].replace('data: ', ''))
result = result_data['result']['content'][0]['text']
result_dict = json.loads(result)
print(f"Found: {result_dict['found']}")
print(f"Results: {json.dumps(result_dict['results'][:2], indent=2)}")

# Test reverse lookup
reverse_req = {
    "jsonrpc": "2.0",
    "id": 4,
    "method": "tools/call",
    "params": {
        "name": "lookup_bokmal_to_samisk",
        "arguments": {
            "word": "bestemor",
            "language": "sma"
        }
    }
}

print("\n=== Testing Tool: lookup_bokmal_to_samisk ===")
print("Query: 'bestemor' (Bokmål) → South Samisk")
r4 = httpx.post('http://localhost:9000/mcp', json=reverse_req, headers=HEADERS)
result_data = json.loads(r4.text.split('\n')[1].replace('data: ', ''))
result = result_data['result']['content'][0]['text']
result_dict = json.loads(result)
print(f"Found: {result_dict['found']}")
print(f"Results: {json.dumps(result_dict['results'][:2], indent=2)}")

# Test quiz gen
quiz_req = {
    "jsonrpc": "2.0",
    "id": 5,
    "method": "tools/call",
    "params": {
        "name": "generate_vocabulary_quiz",
        "arguments": {
            "language": "sme",
            "num_questions": 3
        }
    }
}

print("\n=== Testing Tool: generate_vocabulary_quiz ===")
r5 = httpx.post('http://localhost:9000/mcp', json=quiz_req, headers=HEADERS)
result_data = json.loads(r5.text.split('\n')[1].replace('data: ', ''))
result = result_data['result']['content'][0]['text']
result_dict = json.loads(result)
print(f"Generated {result_dict['num_questions']} questions for {result_dict['language']}")
print(f"First question: {result_dict['questions'][0]['question']}")

print("\n✓ All tests passed!")
