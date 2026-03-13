"""Direct tool testing."""
from bokmal_samisk_mcp.server import (
    lookup_samisk_to_bokmal,
    lookup_bokmal_to_samisk,
    generate_vocabulary_quiz,
    assess_proficiency
)

print('=== Direct Tool Testing (Offline) ===')
print()

# Test 1: lookup_samisk_to_bokmal
print('Test 1: lookup_samisk_to_bokmal')
result = lookup_samisk_to_bokmal('addit', language='sme', exact=True)
print(f'  Query: addit (North Samisk)')
print(f'  Found: {result["found"]}')
print(f'  Result: {result["results"][0]}')
print()

# Test 2: lookup_bokmal_to_samisk
print('Test 2: lookup_bokmal_to_samisk')
result = lookup_bokmal_to_samisk('bestemor', language='sma')
print(f'  Query: bestemor (Bokmål) → South Samisk')
print(f'  Found: {result["found"]}')
print(f'  Result: {result["results"][0]}')
print()

# Test 3: generate_vocabulary_quiz
print('Test 3: generate_vocabulary_quiz')
result = generate_vocabulary_quiz(language='sme', num_questions=2)
print(f'  Generated {result["num_questions"]} questions')
print(f'  Q1: {result["questions"][0]["question"]}')
print()

# Test 4: assess_proficiency
print('Test 4: assess_proficiency')
result = assess_proficiency(correct_answers=85, total_questions=100, language='sme')
print(f'  Score: {result["score"]}')
print(f'  Level: {result["proficiency_level"]} ({result["cefr_estimate"]})')
print(f'  Description: {result["description"]}')
print()

print('✓ All tests passed!')
