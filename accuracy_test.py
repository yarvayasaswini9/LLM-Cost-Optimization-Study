
import time
import csv
import re
from google import genai

# Connect to Gemini
client = genai.Client()
model = "gemini-3.5-flash-lite"

# Sample invoices and their correct Order IDs
invoices = [
    ("Invoice No: 9912\nOrder ID: ORD-5012", "ORD-5012"),
    ("Invoice No: 5821\nOrder ID: ORD-7821", "ORD-7821"),
    ("Invoice No: 7346\nOrder ID: ORD-6346", "ORD-6346"),
    ("Invoice No: 12005\nOrder ID: ORD-2005", "ORD-2005"),
    ("Invoice No: 4689\nOrder ID: ORD-4689", "ORD-4689")
]

# Three prompt styles
prompt_styles = {
    "A_Original": "Extract the Order ID from this invoice. Return only the ID:\n",
    "B_Short": "Find Order ID:\n",
    "C_Structured": "Return only the Order ID, not the invoice number. Invoice:\n"
}

# Estimated prices per million tokens (USD)
INPUT_PRICE = 0.30
OUTPUT_PRICE = 2.50

filename = "accuracy_results.csv"

# Create CSV file and write column headings
with open(filename, "w", newline="") as file:
    writer = csv.writer(file)
    writer.writerow([
        "Prompt Style",
        "Expected ID",
        "Response",
        "Correct",
        "Input Tokens",
        "Output Tokens",
        "Latency",
        "Estimated Cost USD"
    ])

# Run the experiment
for invoice_text, expected_id in invoices:

    for style, instruction in prompt_styles.items():

        prompt = instruction + invoice_text
        response = None
        latency = 0

        # Retry temporary server errors up to 3 times
        for attempt in range(3):
            try:
                start = time.time()

                response = client.models.generate_content(
                    model=model,
                    contents=prompt,
                    config={
                        "temperature": 0,
                        "max_output_tokens": 30
                    }
                )

                latency = time.time() - start
                break

            except Exception as error:
                if "503" in str(error) and attempt < 2:
                    print("Temporary server issue. Retrying...")
                    time.sleep(5)
                else:
                    print("Request failed:", error)

        # Skip this test if all attempts failed
        if response is None:
            continue

        # Read model response and token usage
        answer = (response.text or "").strip()
        usage = response.usage_metadata

        input_tokens = usage.prompt_token_count
        output_tokens = usage.candidates_token_count

        # Calculate estimated cost
        cost = (
            input_tokens * INPUT_PRICE +
            output_tokens * OUTPUT_PRICE
        ) / 1_000_000

        # Check whether the returned Order ID is correct
        found_ids = re.findall(r"\bORD-\d+\b", answer.upper())
        correct = found_ids == [expected_id.upper()]

        # Display results
        print("\nPROMPT:", style)
        print("EXPECTED:", expected_id)
        print("ANSWER:", answer)
        print("CORRECT:", correct)
        print("INPUT TOKENS:", input_tokens)
        print("OUTPUT TOKENS:", output_tokens)
        print("LATENCY:", round(latency, 3))
        print("COST:", cost)

        # Save each result immediately
        with open(filename, "a", newline="") as file:
            writer = csv.writer(file)
            writer.writerow([
                style,
                expected_id,
                answer,
                "Yes" if correct else "No",
                input_tokens,
                output_tokens,
                round(latency, 3),
                cost
            ])

print("\nExperiment finished!")
print("Results saved in", filename)

