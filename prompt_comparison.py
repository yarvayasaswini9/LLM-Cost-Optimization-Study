
import time
import csv
from google import genai

client = genai.Client()
model = "gemini-3.5-flash-lite"

prompts = {
    "A_Original": "Extract the order ID from: Invoice #9912.",
    "B_Short": "Order ID from Invoice #9912?",
    "C_Structured": "Return only the ID. Invoice: #9912"
}

INPUT_PRICE = 0.30
OUTPUT_PRICE = 2.50

results = []

for name, prompt in prompts.items():

    start = time.time()

    response = client.models.generate_content(
        model=model,
        contents=prompt
    )

    latency = time.time() - start
    usage = response.usage_metadata

    input_tokens = usage.prompt_token_count
    output_tokens = usage.candidates_token_count

    cost = (
        input_tokens * INPUT_PRICE +
        output_tokens * OUTPUT_PRICE
    ) / 1_000_000

    results.append([
        name,
        response.text,
        input_tokens,
        output_tokens,
        round(latency, 3),
        cost
    ])

    print("\nPROMPT:", name)
    print("RESPONSE:", response.text)
    print("INPUT:", input_tokens)
    print("OUTPUT:", output_tokens)
    print("LATENCY:", round(latency, 3))
    print("COST:", cost)

with open("prompt_comparison.csv", "w", newline="") as f:
    writer = csv.writer(f)

    writer.writerow([
        "Prompt",
        "Response",
        "Input Tokens",
        "Output Tokens",
        "Latency",
        "Estimated Cost USD"
    ])

    writer.writerows(results)

print("\nComparison saved to prompt_comparison.csv")

