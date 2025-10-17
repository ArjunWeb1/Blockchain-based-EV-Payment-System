import os
import pandas as pd
import numpy as np
import joblib
import time
import serial
from blockchain import Blockchain

# ---------------- PARAMETERS ----------------
battery_capacity = 60      # kWh
efficiency = 0.15          # kWh/km
token_value = 10
wallet_file = "wallet_balance.txt"
excel_file = "EV_log.xlsx"
V_min, V_max, V_nom = 3.0, 4.2, 3.7
pack_voltage = 400
home_rate = 8
fast_rate = 600 / 30
safety_buffer = 0.8

# ---------------- WALLET ----------------
wallet_balance = 100
if os.path.exists(wallet_file):
    with open(wallet_file, "r") as f:
        wallet_balance = int(f.read())

# ---------------- BLOCKCHAIN ----------------
bc = Blockchain()

# ---------------- ARDUINO ----------------
arduino = None
for port in ["COM11", "COM3", "COM4"]:
    try:
        arduino = serial.Serial(port, 9600, timeout=1)
        time.sleep(2)
        arduino.flushInput()
        print(f"[INFO] Arduino connected on {port}")
        break
    except:
        continue
if not arduino:
    print("[SIMULATION] Arduino not connected.")

def send_arduino(cmd):
    if arduino:
        arduino.write((cmd + "\n").encode())
    print(f"[LCD/Arduino] {cmd}")

# ---------------- LOAD MODELS ----------------
soc_model = joblib.load("soc_model.pkl")
mode_model = joblib.load("mode_model.pkl")
scaler = joblib.load("scaler.pkl")

# ---------------- EXCEL LOG ----------------
columns = [
    "Distance(km)", "V_battery(V)", "I_batt(A)",
    "SOC_voltage(%)", "SOC_coulomb(%)", "SOC_available(%)",
    "Deficit_energy(kWh)", "Charging_mode",
    "Tokens_used", "Wallet_balance", "Status"
]
data_log = []

print("\n=== ⚡ EV Smart Charging System ===")

while True:
    try:
        # ---- INPUT ----
        distance_input = input("\nEnter distance to travel (km): ").strip()
        distance = float(distance_input) if distance_input.replace(".", "", 1).isdigit() else 0.0

        voltage_input = input("Do you know battery voltage? [Y/N]: ").strip().upper()
        if voltage_input == "Y":
            V_input = input("Enter battery voltage (V): ").strip()
            V_battery = float(V_input) if V_input.replace(".", "", 1).isdigit() else V_nom
        else:
            V_battery = V_nom

        # ---- COMPUTE FEATURES ----
        energy_used = distance * efficiency
        I_batt = (energy_used * 1000) / pack_voltage
        SOC_voltage = ((V_battery - V_min) / (V_max - V_min)) * 100
        SOC_coulomb = SOC_voltage + (I_batt / (battery_capacity * 1000 / V_nom)) * 100
        SOC_coulomb = min(SOC_coulomb, 100)
        SOC_available = min(SOC_voltage, SOC_coulomb) * safety_buffer
        deficit_energy = max(0, distance * efficiency - SOC_available / 100 * battery_capacity)

        # ---- ML PREDICTION ----
        X_input = pd.DataFrame([[distance, energy_used, V_battery, I_batt, deficit_energy]],
                               columns=["distance", "energy_used", "V_battery", "I_batt", "deficit_energy"])
        X_scaled = scaler.transform(X_input)
        soc_pred = float(np.clip(soc_model.predict(X_scaled)[0], 0, 100))
        mode_pred = int(mode_model.predict(X_scaled)[0])
        mode = "home" if mode_pred == 0 else "fast"
        rate = home_rate if mode == "home" else fast_rate

        # ---- TOKENS ----
        available_energy = (soc_pred / 100) * battery_capacity
        deficit_energy = max(energy_used - available_energy, 0)
        cost = deficit_energy * rate
        tokens_required = round(cost / token_value)

        # ---- DECISION & ARDUINO ----
        if deficit_energy == 0:
            status = "✅ Battery sufficient. No charging needed."
            send_arduino("STOP")  # Stop LED
            tokens_used = 0

        elif wallet_balance >= tokens_required:
            wallet_balance -= tokens_required
            with open(wallet_file, "w") as f:
                f.write(str(wallet_balance))
            status = f"⚡ Charging in progress ({mode})"

            # Send START once to Arduino
            send_arduino("START")

            # Simulate charging duration (seconds)
            charging_time_sec = 5
            for sec in range(charging_time_sec):
                print(f"[Charging] {sec+1}/{charging_time_sec} sec")
                time.sleep(1)

            # Stop blinking after charging
            send_arduino("STOP")
            tokens_used = tokens_required

        else:
            status = "❌ Insufficient tokens. Charging denied!"
            send_arduino("ERROR")  # Red LED
            tokens_used = 0

        # ---- BLOCKCHAIN ----
        bc.add_block(soc_pred, distance, mode, deficit_energy, tokens_used, wallet_balance)
        bc.display(last_n=3)

        # ---- EXCEL LOG ----
        new_row = [
            distance, V_battery, I_batt,
            SOC_voltage, SOC_coulomb, SOC_available,
            deficit_energy, mode, tokens_used, wallet_balance, status
        ]
        data_log.append(new_row)
        pd.DataFrame(data_log, columns=columns).to_excel(excel_file, index=False)

        # ---- CONSOLE OUTPUT ----
        print("\n--- 🔋 EV Summary ---")
        print(f"Distance: {distance} km | Mode: {mode}")
        print(f"SOC Predicted: {soc_pred:.2f}% | Available: {SOC_available:.2f}%")
        print(f"Energy Deficit: {deficit_energy:.2f} kWh | Tokens Used: {tokens_used}")
        print(f"Wallet Balance: {wallet_balance}")
        print(f"Status: {status}")

        # ---- USER OPTIONS ----
        choice = input("\n[C]ontinue, [R]echarge, [Q]uit: ").strip().upper()
        if choice == "R":
            amt = int(input("Enter tokens to add: "))
            wallet_balance += amt
            with open(wallet_file, "w") as f:
                f.write(str(wallet_balance))
            print(f"[INFO] Added {amt} tokens. New balance: {wallet_balance}")
        elif choice == "Q":
            print("Exiting EV Charging System...")
            break

    except Exception as e:
        print("⚠️ Error:", e)
