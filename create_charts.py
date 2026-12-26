import pandas as pd
import matplotlib.pyplot as plt

# Read the original experiment results
df = pd.read_csv("model_comparison_results_backup.csv")

# Calculate metrics for each model
summary = []

for model, group in df.groupby("Model", sort=False):
    successful = group[group["Response"] != "API ERROR"]
    correct = successful[successful["Correct"] == "Yes"]

    summary.append({
        "Model": model,
        "Accuracy": len(correct) / len(successful) * 100 if len(successful) else 0,
        "Completion": len(successful) / len(group) * 100 if len(group) else 0,
        "Latency": successful["Latency"].astype(float).mean(),
        "Cost": successful["Estimated Cost USD"].astype(float).mean() if len(successful)
         else 0
    })

results = pd.DataFrame(summary)

# Chart 1: Accuracy and completion rate
results.plot(
    x="Model",
    y=["Accuracy", "Completion"],
    kind="bar",
    figsize=(9, 5)
)
plt.ylabel("Percentage (%)")
plt.title("Model Accuracy and Completion Rate")
plt.xticks(rotation=15, ha="right")
plt.ylim(0, 110)
plt.tight_layout()
plt.savefig("accuracy_completion_chart.png", dpi=300)
plt.close()

# Chart 2: Average latency
results.plot(
    x="Model",
    y="Latency",
    kind="bar",
    legend=False,
    figsize=(9, 5)
)
plt.ylabel("Seconds")
plt.title("Average Response Latency")
plt.xticks(rotation=15, ha="right")
plt.tight_layout()
plt.savefig("latency_chart.png", dpi=300)
plt.close()

# Chart 3: Estimated total cost
results.plot(
    x="Model",
    y="Cost",
    kind="bar",
    legend=False,
    figsize=(9, 5)
)
plt.ylabel("Estimated cost (USD)")
plt.title("Average Estimated Cost per Successful Request")
plt.xticks(rotation=15, ha="right")
plt.tight_layout()
plt.savefig("cost_chart.png", dpi=300)
plt.close()

print("Three comparison charts created successfully!")
print("1. accuracy_completion_chart.png")
print("2. latency_chart.png")
print("3. cost_chart.png")
