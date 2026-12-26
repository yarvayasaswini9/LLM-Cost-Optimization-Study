
import csv
import statistics
from pathlib import Path

OUTPUT_FILE = "LLM_Cost_Optimization_Report.txt"

ORIGINAL_CSV = "model_comparison_results_backup.csv"
VALIDATION_CSV = "single_test_results.csv"

MODEL_NAMES = {
    "gemini-3.5-flash-lite": "Gemini 3.5 Flash-Lite",
    "gemini-3.1-flash-lite": "Gemini 3.1 Flash-Lite",
    "gemini-3.5-flash": "Gemini 3.5 Flash",
}


def read_csv(filename):
    with open(filename, newline="") as file:
        return list(csv.DictReader(file))


def number(value):
    if value is None or value.strip() == "":
        return None
    try:
        return float(value)
    except ValueError:
        return None


def write_model_summary(output, model, rows):
    completed = [
        row for row in rows
        if row["Response"] != "API ERROR"
    ]

    correct = [
        row for row in completed
        if row["Correct"] == "Yes"
    ]

    total = len(rows)
    success_count = len(completed)

    accuracy = (
        len(correct) / success_count * 100
        if success_count else 0
    )

    completion = (
        success_count / total * 100
        if total else 0
    )

    latencies = [
        number(row["Latency"])
        for row in completed
        if number(row["Latency"]) is not None
    ]

    costs = [
        number(row["Estimated Cost USD"])
        for row in completed
        if number(row["Estimated Cost USD"]) is not None
    ]

    input_tokens = [
        number(row["Input Tokens"])
        for row in completed
        if number(row["Input Tokens"]) is not None
    ]

    output_tokens = [
        number(row["Output Tokens"])
        for row in completed
        if number(row["Output Tokens"]) is not None
    ]

    output.write("\n" + "-" * 65 + "\n")
    output.write(MODEL_NAMES.get(model, model) + "\n")
    output.write("-" * 65 + "\n")

    output.write(f"Requests attempted: {total}\n")
    output.write(f"Successful requests: {success_count}\n")
    output.write(f"Correct responses: {len(correct)}\n")
    output.write(f"Completion rate: {completion:.1f}%\n")

    if success_count:
        output.write(f"Accuracy among successful requests: {accuracy:.1f}%\n")
    else:
        output.write("Accuracy: No successful requests\n")

    if latencies:
        output.write(f"Average latency: {statistics.mean(latencies):.3f} seconds\n")
        output.write(f"Median latency: {statistics.median(latencies):.3f} seconds\n")

    if costs:
        output.write(f"Total estimated cost: ${sum(costs):.7f}\n")

    if input_tokens:
        output.write(f"Average input tokens: {statistics.mean(input_tokens):.2f}\n")

    if output_tokens:
        output.write(f"Average output tokens: {statistics.mean(output_tokens):.2f}\n")


def main():
    original_rows = read_csv(ORIGINAL_CSV)
    validation_rows = read_csv(VALIDATION_CSV)

    with open(OUTPUT_FILE, "w") as output:
        output.write("=" * 65 + "\n")
        output.write("          LLM COST OPTIMIZATION STUDY\n")
        output.write("=" * 65 + "\n")

        output.write("\n1. OBJECTIVE\n")
        output.write("Compare Gemini models for invoice Order ID extraction.\n")
        output.write("Evaluate accuracy, completion, latency and estimated cost.\n")

        output.write("\n2. ORIGINAL EXPERIMENT\n")
        output.write("Five invoice test cases per model were intended.\n")
        output.write("Original results are read from the preserved CSV backup.\n")

        models = list(dict.fromkeys(
            row["Model"] for row in original_rows
        ))

        for model in models:
            rows = [
                row for row in original_rows
                if row["Model"] == model
            ]
            write_model_summary(output, model, rows)

        output.write("\n\n3. ONE-INVOICE VALIDATION TEST\n")
        output.write("This is a separate test, not part of the original experiment.\n")

        for row in validation_rows:
            output.write(f"Model: {row['Model']}\n")
            output.write(f"Expected ID: {row['Expected ID']}\n")
            output.write(f"Response: {row['Response']}\n")
            output.write(f"Correct: {row['Correct']}\n")
            output.write(f"Input tokens: {row['Input Tokens']}\n")
            output.write(f"Output tokens: {row['Output Tokens']}\n")
            output.write(f"Reported thinking tokens: {row['Thinking Tokens']}\n")
            output.write(f"Latency: {row['Latency']} seconds\n")
            output.write(f"Estimated cost: ${float(row['Estimated Cost USD']):.7f}\n")

        output.write("\n4. API LIMITATIONS\n")
        output.write("- Original Gemini 3.5 Flash results include quota failures.\n")
        output.write("- Its successful-only accuracy is not its overall completion rate.\n")
        output.write("- The one-invoice validation is too small for broad conclusions.\n")

        output.write("\n5. THINKING TOKEN NOTES\n")
        output.write("- Original CSV did not record thinking-token counts.\n")
        output.write("- The new validation test records reported thinking tokens.\n")
        output.write("- A reported zero does not prove that no internal thinking occurred.\n")

        output.write("\n6. COST AND STUDY LIMITATIONS\n")
        output.write("- Costs use the assumed prices in the experiment script.\n")
        output.write("- They are estimates, not confirmed billing charges.\n")
        output.write("- Only five original invoices were tested per model.\n")
        output.write("- Latency can vary with network and API conditions.\n")

        output.write("\n7. CONCLUSION\n")
        output.write("The original experiment provides preliminary evidence for comparing\n")
        output.write("model accuracy, speed and estimated cost on invoice extraction.\n")
        output.write("Results should be validated with a larger test dataset.\n")

        output.write("\n" + "=" * 65 + "\n")
        output.write("                  END OF REPORT\n")
        output.write("=" * 65 + "\n")

    print("Report created:", OUTPUT_FILE)


if __name__ == "__main__":
    main()

