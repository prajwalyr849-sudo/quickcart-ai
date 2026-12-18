from app.recipe_intelligence.intent_parser import parse_recipe_request

tests = [
    'Paneer butter masala',
    'Vegetable pulao', 
    'Masala dosa',
    'Paneer butter masala for 4 people',
    'Vegetable pulao for 4 people',
    'Masala dosa for 4 people',
]

for t in tests:
    result = parse_recipe_request(t)
    print(f'Query: "{t}"')
    print(f'  dish: {result.get("dish")}')
    print(f'  servings: {result.get("servings")}')
    print(f'  parsed: {result.get("parsed_successfully")}')
    print(f'  error: {result.get("error")}')
    print()
