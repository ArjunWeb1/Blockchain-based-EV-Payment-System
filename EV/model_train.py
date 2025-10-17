import json
import pandas as pd
import numpy as np
from sklearn.ensemble import GradientBoostingRegressor, GradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
import joblib

# ---------------- Load Data ----------------
with open("EV_data.json", "r") as f:
    raw = json.load(f)

df = pd.DataFrame(raw)

# ---------------- Clean Columns ----------------
df = df.rename(columns={
    "V_battery(V)": "V_battery",
    "energy_used(kWh)": "energy_used",
    "SOC_available(%)": "SOC_available"
})

# ---------------- Derived Features ----------------
pack_voltage = 400  # volts
battery_capacity = 60  # kWh

df["I_batt"] = (df["energy_used"] * 1000) / pack_voltage
df["deficit_energy"] = np.maximum(0, df["energy_used"] - df["SOC_available"] / 100 * battery_capacity)

# ---------------- Feature & Target ----------------
features = ["distance", "energy_used", "V_battery", "I_batt", "deficit_energy"]
X = df[features]

y_soc = df["SOC_available"]
y_mode = df["mode_of_charging"].map({"home": 0, "fast": 1})

# ---------------- Scale Features ----------------
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# ---------------- Split ----------------
X_train, X_val, y_soc_train, y_soc_val = train_test_split(
    X_scaled, y_soc, test_size=0.2, random_state=42
)
_, _, y_mode_train, y_mode_val = train_test_split(
    X_scaled, y_mode, test_size=0.2, random_state=42
)

# ---------------- Train Regressor (SOC Model) ----------------
soc_model = GradientBoostingRegressor(
    n_estimators=250, learning_rate=0.08, max_depth=3, random_state=42
)
soc_model.fit(X_train, y_soc_train)
mae = np.mean(np.abs(soc_model.predict(X_val) - y_soc_val))
print(f"✅ SOC model trained — Validation MAE: {mae:.2f}%")

# ---------------- Train Classifier (Mode Model) ----------------
mode_model = GradientBoostingClassifier(
    n_estimators=150, learning_rate=0.1, max_depth=3, random_state=42
)
mode_model.fit(X_train, y_mode_train)
accuracy = (mode_model.predict(X_val) == y_mode_val).mean() * 100
print(f"✅ Mode model trained — Validation Accuracy: {accuracy:.2f}%")

# ---------------- Save Models ----------------
joblib.dump(soc_model, "soc_model.pkl")
joblib.dump(mode_model, "mode_model.pkl")
joblib.dump(scaler, "scaler.pkl")

# ---------------- Console Explanation ----------------
print("\n🎯 Models and scaler saved successfully.")

print(" - Validation MAE around 2–5% is excellent for SOC prediction.")
print(" - Mode prediction accuracy around 90–95% is realistic.")
print(" - 100% accuracy would indicate overfitting, which we avoid.")
