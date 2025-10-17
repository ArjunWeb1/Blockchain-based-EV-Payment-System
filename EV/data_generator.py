import json
import random
import math
import pandas as pd

# ---------------- PARAMETERS ----------------
data_points = 5000
battery_capacity = 60       # kWh, typical EV
V_min = 3.0
V_max = 4.2
efficiency = 0.15           # kWh/km
safety_buffer = 0.8         # 80% usable SOC
home_rate = 8               # ₹/kWh
fast_rate = 600 / 30        # ₹/kWh
token_value = 10
V_nom = 3.7                 # nominal voltage for current estimation

data = []

for i in range(data_points):
    # 1️⃣ Distance
    distance = random.uniform(10, 400)

    # 2️⃣ SOC required
    SOC_required = min(100, (distance * efficiency / battery_capacity) * 100)

    # 3️⃣ Reference charge
    charge_ref = random.uniform(20, 100)

    # 4️⃣ Voltage-based SOC
    V_battery = V_min + (charge_ref / 100) * (V_max - V_min)
    SOC_voltage = ((V_battery - V_min) / (V_max - V_min)) * 100

    # 5️⃣ Coulomb counting SOC
    energy_used = distance * efficiency  # kWh
    I_batt = (energy_used * 1000) / V_nom  # A
    SOC_coulomb = SOC_voltage + (I_batt / (battery_capacity * 1000 / V_nom) * 100)
    SOC_coulomb = min(SOC_coulomb, 100)

    # 6️⃣ SOC available
    SOC_available = min(SOC_voltage, SOC_coulomb) * safety_buffer

    # 7️⃣ Charging mode
    mode = "fast" if SOC_available < 30 or distance > 150 else "home"

    # 8️⃣ Deficit energy
    deficit_energy = max(0, distance * efficiency - SOC_available / 100 * battery_capacity)

    # 9️⃣ Tokens
    rate = fast_rate if mode == "fast" else home_rate
    tokens_required = math.ceil((deficit_energy * rate) / token_value)

    # 10️⃣ Append data
    data.append({
        "distance": round(distance, 2),
        "SOC_required(%)": round(SOC_required, 2),
        "SOC_available(%)": round(SOC_available, 2),
        "V_battery(V)": round(V_battery, 3),
        "mode_of_charging": mode,
        "energy_used(kWh)": round(energy_used, 2),
        "tokens_required": tokens_required
    })

# ---------------- Save ----------------
json_file = "EV_data.json"
excel_file = "EV_data.xlsx"

with open(json_file, "w") as f:
    json.dump(data, f, indent=4)

pd.DataFrame(data).to_excel(excel_file, index=False)

print(f"✅ {data_points} EV data points saved as {json_file} and {excel_file}.")
