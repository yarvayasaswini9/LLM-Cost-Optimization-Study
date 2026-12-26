
import time
import csv
import re
from google import genai

client = genai.Client()

# Standard paid pricing estimates in USD per 1 million tokens
model = "gemini-3.5-flash-lite"
input_price = 0.30
output_price = 2.50

# One test invoice
invoice = "Invoice No: 9912\nOrder ID: ORD-5012"
expected_id = "ORD-5012"

prompt = (
    "Extract the Order ID from this invoice. "
    "Return exactly the ID in the format ORD-1234. "
    "Do not return the invoice number or an explanation. "
    "If no Order ID exists, return NOT_FOUND.\n"
    + invoice
)

print("\n===== ONE-REQUEST TEST =====")
print("Model:", model)
print("Expected ID:", expected_id)

try:
    start = time.time()

    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config={"max_output_tokens": 1024}
    )

    latency = time.time() - start
    answer = response.text or ""
    usage = response.usage_metadata

    input_tokens = (
        getattr(usage, "prompt_token_count", None)
        if usage else None
    )

    output_tokens = (
        getattr(usage, "candidates_token_count", None)
        if usage else None
    )

    thought_tokens = (
        getattr(usage, "thoughts_token_count", 0) or 0
        if usage else 0
    )

    found_ids = re.findall(r"\bORD-\d+\b", answer.upper())
    correct = found_ids == [expected_id.upper()]

    if input_tokens is not None and output_tokens is not None:
        cost = (
            input_tokens * input_price
            + (output_tokens + thought_tokens) * output_price
        ) / 1_000_000
    else:
        cost = None

    print("\nResponse:", answer)
    print("Correct:", correct)
    print("Input tokens:", input_tokens)
    print("Output tokens:", output_tokens)
    print("Thinking tokens:", thought_tokens)
    print("Latency:", round(latency, 3), "seconds")
    print("Estimated cost USD:", cost)

    # Save to a separate CSV file
    with open(
        "single_test_results.csv",
        "w",
        newline=""
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            "Model",
            "Expected ID",
            "Response",
            "Correct",
            "Input Tokens",
            "Output Tokens",
            "Thinking Tokens",
            "Latency",
            "Estimated Cost USD"
        ])

        writer.writerow([
            model,
            expected_id,
            answer,
            "Yes" if correct else "No",
            input_tokens,
            output_tokens,
            thought_tokens,
            round(latency, 3),
            cost
        ])

    print("\nResults saved to single_test_results.csv")

except Exception as error:
    print("\nAPI request failed:")
    print(error)
    print("\nNo automatic retries were attempted.")

