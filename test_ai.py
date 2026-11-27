from modules.argo_data import load_multi_ocean_archive
from modules.ai_chat import get_ai_response

df = load_multi_ocean_archive()

print("Welcome to FloatChat AI Test Runner!")
sample_questions = [
    "Compare Atlantic and Pacific oceans in salinity and temperature",
    "What are the temperature and salinity between 200m and 500m depth?",
    "Where is the thermocline located and why does it matter?"
]

for q in sample_questions:
    print(f"\n==========================================")
    print(f"Testing Question: {q}")
    print(f"==========================================")
    ans = get_ai_response(q, df, ocean_name="All Oceans Comparison")
    print(ans)

print("\nAI Chat tests completed!")
