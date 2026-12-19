
import pandas as pd
import random
from datetime import datetime, timedelta
from pathlib import Path

# Set random values
random.seed(42)

# Create data folder
DATA_DIR = Path(__file__).resolve().parent / "data"
DATA_DIR.mkdir(exist_ok=True)

# 1. Create bank accounts
accounts = []

for i in range(1, 41):
    accounts.append({
        "account_id": f"A{i:03d}",
        "account_type": "Customer",
        "city": random.choice(["Jaipur", "Delhi", "Mumbai", "Pune"])
    })

for i in range(1, 9):
    accounts.append({
        "account_id": f"M{i:03d}",
        "account_type": "Merchant",
        "city": random.choice(["Jaipur", "Delhi", "Mumbai", "Pune"])
    })

# Hidden suspicious accounts
mule_accounts = [f"X{i:03d}" for i in range(1, 7)]

for account_id in mule_accounts:
    accounts.append({
        "account_id": account_id,
        "account_type": "Customer",
        "city": random.choice(["Jaipur", "Delhi", "Mumbai", "Pune"])
    })

accounts_df = pd.DataFrame(accounts)

# 2. Create transactions
transactions = []
transaction_number = 1

start_date = datetime(2026, 1, 1)

def add_transaction(sender, receiver, amount, timestamp, tx_type):

    global transaction_number

    transactions.append({
        "transaction_id": f"T{transaction_number:04d}",
        "sender_account": sender,
        "receiver_account": receiver,
        "amount": round(amount, 2),
        "timestamp": timestamp,
        "transaction_type": tx_type
    })

    transaction_number += 1


normal_accounts = [f"A{i:03d}" for i in range(1, 41)]
merchants = [f"M{i:03d}" for i in range(1, 9)]

# 3. Generate 180 normal transactions
for i in range(180):

    sender = random.choice(normal_accounts)

    receiver = random.choice(normal_accounts + merchants)

    while receiver == sender:
        receiver = random.choice(normal_accounts + merchants)

    amount = random.uniform(100, 15000)

    timestamp = start_date + timedelta(
        minutes=random.randint(0, 43200)
    )

    add_transaction(
        sender,
        receiver,
        amount,
        timestamp,
        random.choice(["P2P Transfer", "Merchant Payment"])
    )

# 4. Generate suspicious account transactions
for mule in mule_accounts:

    senders = random.sample(normal_accounts, 3)

    for sender in senders:

        add_transaction(
            sender,
            mule,
            random.uniform(3000, 10000),
            start_date + timedelta(minutes=random.randint(1, 20)),
            "P2P Transfer"
        )

# 5. Generate rapid fund movement and circular transfers
for i in range(len(mule_accounts)):

    current_mule = mule_accounts[i]
    next_mule = mule_accounts[(i + 1) % len(mule_accounts)]

    for j in range(2):

        add_transaction(
            current_mule,
            next_mule,
            random.uniform(2500, 9000),
            start_date + timedelta(minutes=30 + i * 5 + j),
            "P2P Transfer"
        )

# 6. Create actual account labels
ground_truth = []

for account in accounts_df["account_id"]:

    ground_truth.append({
        "account_id": account,
        "actual_label": 1 if account in mule_accounts else 0
    })

ground_truth_df = pd.DataFrame(ground_truth)

# 7. Save CSV files
transactions_df = pd.DataFrame(transactions)

accounts_df.to_csv(DATA_DIR / "accounts.csv", index=False)

transactions_df.to_csv(DATA_DIR / "transactions.csv", index=False)

ground_truth_df.to_csv(DATA_DIR / "ground_truth.csv", index=False)

# 8. Display results
print("\n================================")
print("DATA GENERATION COMPLETED!")
print("================================")

print("\nTotal Accounts:", len(accounts_df))
print("Total Transactions:", len(transactions_df))
print("Total Ground Truth Labels:", len(ground_truth_df))

print("\nSuspicious Accounts:", len(mule_accounts))
print("Normal Accounts:", len(accounts_df) - len(mule_accounts))

print("\nAccounts Preview:")
print(accounts_df.head())

print("\nTransactions Preview:")
print(transactions_df.head())

print("\nGround Truth Preview:")
print(ground_truth_df.head())

print("\nCSV files saved in:", DATA_DIR)
print("\nAll files generated successfully!")
