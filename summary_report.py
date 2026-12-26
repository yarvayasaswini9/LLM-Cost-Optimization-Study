
import csv
from collections import defaultdict

results = defaultdict(list)

with open("accuracy_results.csv", "r") as file:
    reader = csv.DictReader(file)

    for row in reader:
        results[row["Prompt Style"]].append(row)

print("\n===== LLM COST OPTIMIZATION REPORT =====")

for prompt, rows in results.items():

    total = len(rows)
    correct = sum(1 for r in rows if r["Correct"] == "Yes")

    accuracy = (correct / total) * 100

    avg_input = sum(
        int(r["Input Tokens"]) for r in rows
    ) / total

    avg_output = sum(
        int(r["Output Tokens"]) for r in rows
    ) / total

    avg_cost = sum(
        float(r["Estimated Cost USD"]) for r in rows
    ) / total

    avg_latency = sum(
        float(r["Latency"]) for r in rows
    ) / total

    print("\nPROMPT:", prompt)
    print("Accuracy:", round(accuracy, 2), "%")
    print("Average Input Tokens:", round(avg_input, 2))
    print("Average Output Tokens:", round(avg_output, 2))
    print("Average Cost USD:", f"${avg_cost:.8f}")
    print("Average Latency:", round(avg_latency, 3), "seconds")

print("\n===== REPORT COMPLETED =====")

