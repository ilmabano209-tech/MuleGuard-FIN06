
import pandas as pd
import networkx as nx
from pathlib import Path

# 1. Load CSV files

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

accounts = pd.read_csv(DATA_DIR / "accounts.csv")
transactions = pd.read_csv(DATA_DIR / "transactions.csv")
ground_truth = pd.read_csv(DATA_DIR / "ground_truth.csv")

transactions["timestamp"] = pd.to_datetime(
    transactions["timestamp"]
)

print("\n================================")
print("FRAUD DETECTION STARTED")
print("================================")

# 2. Calculate maximum transactions in a time window

def max_transactions_in_window(times, minutes):

    times = sorted(pd.to_datetime(times))

    if len(times) == 0:
        return 0

    left = 0
    maximum = 0

    for right in range(len(times)):

        while (
            times[right] - times[left]
            > pd.Timedelta(minutes=minutes)
        ):
            left += 1

        maximum = max(maximum, right - left + 1)

    return maximum


# 3. Create transaction network

graph = nx.DiGraph()

graph.add_nodes_from(accounts["account_id"])

for _, row in transactions.iterrows():

    graph.add_edge(
        row["sender_account"],
        row["receiver_account"]
    )

# 4. Find circular transaction groups

cycle_accounts = set()

strong_components = nx.strongly_connected_components(graph)

for component in strong_components:

    if len(component) >= 3:
        cycle_accounts.update(component)

# 5. Analyse every account

risk_results = []

for account_id in accounts["account_id"]:

    incoming = transactions[
        transactions["receiver_account"] == account_id
    ]

    outgoing = transactions[
        transactions["sender_account"] == account_id
    ]

    incoming_count = len(incoming)
    outgoing_count = len(outgoing)

    incoming_burst = max_transactions_in_window(
        incoming["timestamp"].tolist(), 30
    )

    outgoing_burst = max_transactions_in_window(
        outgoing["timestamp"].tolist(), 2
    )

    risk_score = 0
    reasons = []

    # Rapid incoming transactions

    if incoming_burst >= 3:

        risk_score += 30
        reasons.append("Rapid Incoming Transactions")

    # Rapid outgoing transactions

    if outgoing_burst >= 2:

        risk_score += 25
        reasons.append("Rapid Fund Movement")

    # Circular transaction pattern

    if account_id in cycle_accounts:

        risk_score += 35
        reasons.append("Circular Transaction Loop")

    # High transaction activity

    if incoming_count + outgoing_count >= 10:

        risk_score += 10
        reasons.append("High Transaction Activity")

    risk_score = min(risk_score, 100)

    if risk_score >= 50:
        category = "High Risk"

    elif risk_score >= 25:
        category = "Medium Risk"

    else:
        category = "Low Risk"

    if not reasons:
        reasons.append("No Major Suspicious Pattern")

    risk_results.append({
        "account_id": account_id,
        "incoming_count": incoming_count,
        "outgoing_count": outgoing_count,
        "risk_score": risk_score,
        "risk_category": category,
        "reason_codes": ", ".join(reasons)
    })


# 6. Create risk score table

risk_df = pd.DataFrame(risk_results)

risk_df = risk_df.sort_values(
    by="risk_score",
    ascending=False
)

risk_df.to_csv(
    DATA_DIR / "risk_scores.csv",
    index=False
)

print("\nRisk Score Results:")
print(risk_df.head(10).to_string(index=False))


# 7. Evaluate detection results

evaluation = risk_df.merge(
    ground_truth,
    on="account_id"
)

evaluation["predicted_label"] = (
    evaluation["risk_score"] >= 50
).astype(int)

actual = evaluation["actual_label"]
predicted = evaluation["predicted_label"]

true_positive = int(((actual == 1) & (predicted == 1)).sum())
false_positive = int(((actual == 0) & (predicted == 1)).sum())
false_negative = int(((actual == 1) & (predicted == 0)).sum())
true_negative = int(((actual == 0) & (predicted == 0)).sum())

precision = (
    true_positive / (true_positive + false_positive)
    if true_positive + false_positive > 0 else 0
)

recall = (
    true_positive / (true_positive + false_negative)
    if true_positive + false_negative > 0 else 0
)

accuracy = (
    (true_positive + true_negative) / len(evaluation)
    if len(evaluation) > 0 else 0
)

evaluation_results = pd.DataFrame([{
    "True Positives": true_positive,
    "False Positives": false_positive,
    "False Negatives": false_negative,
    "True Negatives": true_negative,
    "Precision": round(precision, 4),
    "Recall": round(recall, 4),
    "Accuracy": round(accuracy, 4)
}])

evaluation_results.to_csv(
    DATA_DIR / "evaluation_results.csv",
    index=False
)

print("\n================================")
print("EVALUATION RESULTS")
print("================================")

print(evaluation_results.to_string(index=False))

print("\n================================")
print("FRAUD DETECTION COMPLETED!")
print("================================")

print("\nFiles saved successfully:")
print("1. risk_scores.csv")
print("2. evaluation_results.csv")
