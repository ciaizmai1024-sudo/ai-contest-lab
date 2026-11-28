"""SYNTHETIC telecom churn data with the field layout of the Telco Customer Churn sample.
Not the official/IBM dataset. Includes blank-string TotalCharges (tenure 0), a few missing values,
and outliers so that every cleaning/IQR step in 学生组模块一 has something real to do.
Run: python3 tools/build_telco_m1_data.py <out_dir>"""
import os
import sys

import numpy as np
import pandas as pd

OUT = sys.argv[1] if len(sys.argv) > 1 else "curriculum/releases/sample-student-m1-v1"
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(42)
n = 2000

tenure = rng.integers(0, 73, n)
contract = rng.choice(["Month-to-month", "One year", "Two year"], n, p=[0.55, 0.24, 0.21])
internet = rng.choice(["DSL", "Fiber optic", "No"], n, p=[0.34, 0.44, 0.22])
phone = rng.choice(["Yes", "No"], n, p=[0.9, 0.1])
base = np.where(internet == "Fiber optic", 85, np.where(internet == "DSL", 55, 22))
monthly = np.round(base + rng.normal(0, 9, n) + np.where(phone == "Yes", 6, 0), 2)
monthly = np.clip(monthly, 18, None)
total = np.round(monthly * tenure + rng.normal(0, 25, n), 2)
total = np.clip(total, 0, None)
# a few extreme outliers in TotalCharges and MonthlyCharges (for the IQR step)
idx = rng.choice(n, 12, replace=False)
total[idx] = total[idx] * 6
monthly[idx[:5]] = monthly[idx[:5]] + 120

churn_p = (0.10 + 0.30 * (contract == "Month-to-month") + 0.15 * (internet == "Fiber optic")
           + 0.10 * (tenure < 12) - 0.05 * (contract != "Month-to-month"))
churn = np.where(rng.random(n) < np.clip(churn_p, 0.02, 0.9), "Yes", "No")

def svc(enabled_if_internet):
    out = np.where(internet == "No", "No internet service", rng.choice(["Yes", "No"], n, p=[0.45, 0.55]))
    return out

df = pd.DataFrame({
    "customerID": [f"{1000 + i:04d}-SYN{i:03d}" for i in range(n)],
    "gender": rng.choice(["Female", "Male"], n),
    "SeniorCitizen": rng.choice([0, 1], n, p=[0.84, 0.16]),
    "Partner": rng.choice(["Yes", "No"], n),
    "Dependents": rng.choice(["Yes", "No"], n, p=[0.3, 0.7]),
    "tenure": tenure,
    "PhoneService": phone,
    "MultipleLines": np.where(phone == "No", "No phone service", rng.choice(["Yes", "No"], n)),
    "InternetService": internet,
    "OnlineSecurity": svc(0),
    "OnlineBackup": svc(0),
    "DeviceProtection": svc(0),
    "TechSupport": svc(0),
    "StreamingTV": svc(0),
    "StreamingMovies": svc(0),
    "Contract": contract,
    "PaperlessBilling": rng.choice(["Yes", "No"], n),
    "PaymentMethod": rng.choice(["Electronic check", "Mailed check", "Bank transfer (automatic)",
                                 "Credit card (automatic)"], n),
    "MonthlyCharges": monthly,
    "TotalCharges": [f"{v:.2f}" for v in total],
    "Churn": churn,
})
# TotalCharges is blank (single space) for brand-new customers (tenure 0), as in the sample data
df.loc[df["tenure"] == 0, "TotalCharges"] = " "
# a few missing payment methods (for the isnull() step)
df.loc[rng.choice(n, 6, replace=False), "PaymentMethod"] = np.nan
path = os.path.join(OUT, "WA_Fn-UseC_-Telco-Customer-Churn.csv")
df.to_csv(path, index=False)
print("wrote", path, "rows", len(df), "blank TotalCharges", int((df["TotalCharges"] == " ").sum()),
      "missing PaymentMethod", int(df["PaymentMethod"].isna().sum()))
