
import time
import csv
import os
from google import genai

client = genai.Client()

model = "gemini-3.5-flash-lite"
prompt = "Extract the order ID from: Invoice #9912."

# Standard published rates per million tokens
INPUT_PRICE = 0.30
OUTPUT_PRICE = 2.50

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

print("MODEL:", model)
print("RESPONSE:", response.text)
print("INPUT TOKENS:", input_tokens)
print("OUTPUT TOKENS:", output_tokens)
print("LATENCY:", round(latency, 3))
print("ESTIMATED COST USD:", cost)

file_exists = os.path.exists("gemini_results.csv")

with open("gemini_results.csv", "a", newline="") as file:
    writer = csv.writer(file)

    if not file_exists or os.path.getsize("gemini_results.csv") == 0:
        writer.writerow([
            "Model", "Input Tokens", "Output Tokens",
            "Latency", "Estimated Cost USD"
        ])

    writer.writerow([
        model, input_tokens, output_tokens,
        round(latency, 3), cost
    ])

print("Results saved to gemini_results.csv")

