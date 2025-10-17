# blockchain.py
import json
import hashlib
from datetime import datetime

class Blockchain:
    def __init__(self, file="ev_blockchain.json"):
        self.file = file
        self.chain = self.load_chain()

    def load_chain(self):
        try:
            with open(self.file, "r") as f:
                return json.load(f)
        except FileNotFoundError:
            return []

    def add_block(self, soc, distance, mode, energy_used, tokens_used, wallet_balance, action="charge"):
        prev_hash = self.chain[-1]["hash"] if self.chain else "0"*64
        block = {
            "index": len(self.chain) + 1,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "prev_hash": prev_hash,
            "data": {
                "action": action,
                "SOC_available(%)": round(soc, 2),
                "Distance(km)": round(distance, 2),
                "Mode_of_Charging": mode,
                "Energy_Used(kWh)": round(energy_used, 2),
                "Tokens_Used": tokens_used,
                "Wallet_Balance": round(wallet_balance, 2)
            }
        }
        block_string = json.dumps(block, sort_keys=True).encode()
        block['hash'] = hashlib.sha256(block_string).hexdigest()
        self.chain.append(block)
        self.save_chain()

    def save_chain(self):
        with open(self.file, "w") as f:
            json.dump(self.chain, f, indent=4)

    def display(self, last_n=3):
        print(f"\n--- ⛓️ EV Blockchain Ledger (last {last_n} blocks) ---")
        for b in self.chain[-last_n:]:
            print(f"Block #{b['index']} | Time: {b['timestamp']}")
            d = b['data']
            print(f"  Action: {d['action']}, Mode: {d['Mode_of_Charging']}, SOC: {d['SOC_available(%)']}%, Energy Used: {d['Energy_Used(kWh)']} kWh, Tokens: {d['Tokens_Used']}, Wallet: ₹{d['Wallet_Balance']}")
            print("---------------------------------------------------")
