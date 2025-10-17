import json
import pandas as pd
import matplotlib.pyplot as plt

# ---------------- Load Blockchain Data ----------------
with open("ev_blockchain.json", "r") as f:
    data = json.load(f)

# Convert blocks to DataFrame
records = []
for block in data:
    b = block["data"]
    records.append({
        "Index": block["index"],
        "Timestamp": pd.to_datetime(block["timestamp"]),
        "SOC": b["SOC_available(%)"] if "SOC_available(%)" in b else b.get("SOC", 0),
        "Distance": b["Distance(km)"] if "Distance(km)" in b else b.get("Distance", 0),
        "Mode": b.get("Mode_of_Charging", b.get("Mode", "home")),
        "Tokens_Used": b.get("Tokens_Used", 0),
        "Wallet_Balance": b.get("Wallet_Balance", 0)
    })

df = pd.DataFrame(records)

# ---------------- Graph Functions ----------------
def plot_soc_vs_distance():
    plt.figure(figsize=(8,5))
    plt.scatter(df["Distance"], df["SOC"], c="blue", alpha=0.7)
    plt.title("SOC vs Distance")
    plt.xlabel("Distance (km)")
    plt.ylabel("SOC (%)")
    plt.grid(True)
    plt.show()

def plot_wallet_balance():
    plt.figure(figsize=(8,5))
    plt.plot(df["Index"], df["Wallet_Balance"], marker="o", color="green", linestyle='-', linewidth=2)
    plt.title("Wallet Balance Over Time")
    plt.xlabel("Block Index")
    plt.ylabel("Wallet Balance (Tokens)")
    plt.grid(True)
    plt.show()

def plot_mode_usage():
    mode_counts = df["Mode"].value_counts()
    plt.figure(figsize=(6,4))
    mode_counts.plot(kind="bar", color=["skyblue", "orange"])
    plt.title("Charging Mode Usage")
    plt.xlabel("Mode Type")
    plt.ylabel("Count")
    plt.xticks(rotation=0)
    plt.grid(axis="y")
    plt.show()

def plot_tokens_used():
    plt.figure(figsize=(8,5))
    plt.bar(df["Index"], df["Tokens_Used"], color="purple", alpha=0.7)
    plt.title("Tokens Used per Transaction")
    plt.xlabel("Block Index")
    plt.ylabel("Tokens Used")
    plt.grid(axis="y")
    plt.show()

# ---------------- User Menu ----------------
def show_menu():
    print("\nSelect a graph to display:")
    print("1. SOC vs Distance")
    print("2. Wallet Balance Over Time")
    print("3. Charging Mode Usage")
    print("4. Tokens Used per Transaction")
    print("Q. Quit")

while True:
    show_menu()
    choice = input("Enter your choice: ").strip().upper()

    if choice == "1":
        plot_soc_vs_distance()
    elif choice == "2":
        plot_wallet_balance()
    elif choice == "3":
        plot_mode_usage()
    elif choice == "4":
        plot_tokens_used()
    elif choice == "Q":
        print("Exiting visualization tool...")
        break
    else:
        print("❌ Invalid choice. Please try again.")
