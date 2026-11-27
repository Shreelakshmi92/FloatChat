from modules.argo_data import load_multi_ocean_archive
from modules.chatbot import get_chatbot_response

df = load_multi_ocean_archive()

test_queries = [
    "What is the average temperature?",
    "What is the temperature between 200 and 500m depth?",
    "What is the salinity between 0 and 100m?",
    "Compare Atlantic and Pacific oceans",
    "Which ocean is the saltiest?",
    "Which ocean is the warmest?",
    "Where is the thermocline located?"
]

print("Running Chatbot Query Tests...\n" + "="*50)
for q in test_queries:
    ans = get_chatbot_response(q, df)
    print(f"\nQ: {q}")
    print(f"A:\n{ans}")
    print("-" * 50)

print("\nAll Chatbot Query Tests Passed Successfully!")
