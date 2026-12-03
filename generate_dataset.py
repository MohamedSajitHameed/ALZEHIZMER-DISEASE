# generate_dataset.py
# Generates a larger, more realistic synthetic dataset for the Alzheimer's
# screening model, following the same feature schema used by the app:
# MMSE (0-30), CDR (0-3), nWBV (0.5-0.9), Age (0-120), Education (0-30)
#
# The relationships between features are loosely based on published patterns
# from dementia research (e.g. OASIS-style studies):
#   - Lower MMSE, higher CDR, lower nWBV, higher age -> higher Alzheimer's likelihood
#   - Education has a smaller, protective-ish effect
# Random noise is added so the model has to learn genuine patterns rather
# than memorize simple thresholds.

import numpy as np
import pandas as pd

np.random.seed(42)

N = 400  # total synthetic patients

records = []
for _ in range(N):
    # Decide the "true" underlying class first (roughly balanced),
    # then sample features consistent with that class, plus noise.
    has_alz = np.random.rand() < 0.45

    if has_alz:
        age = int(np.clip(np.random.normal(76, 8), 55, 95))
        education = int(np.clip(np.random.normal(10, 4), 0, 20))
        mmse = int(np.clip(np.random.normal(18, 5), 0, 26))
        cdr = float(np.random.choice([0.5, 1.0, 1.0, 2.0, 3.0], p=[0.15, 0.35, 0.25, 0.15, 0.10]))
        nwbv = float(np.clip(np.random.normal(0.66, 0.04), 0.55, 0.78))
    else:
        age = int(np.clip(np.random.normal(68, 10), 40, 95))
        education = int(np.clip(np.random.normal(14, 4), 0, 23))
        mmse = int(np.clip(np.random.normal(28, 2), 22, 30))
        cdr = float(np.random.choice([0.0, 0.0, 0.5], p=[0.7, 0.15, 0.15]))
        nwbv = float(np.clip(np.random.normal(0.74, 0.04), 0.62, 0.90))

    # Small chance of label noise / ambiguous real-world cases,
    # which is realistic and helps prevent the model from overfitting
    # to perfectly clean boundaries.
    label = 1 if has_alz else 0
    if np.random.rand() < 0.05:
        label = 1 - label

    records.append({
        "MMSE": mmse,
        "CDR": cdr,
        "nWBV": round(nwbv, 3),
        "Age": age,
        "Education": education,
        "Alzheimer": label,
    })

df = pd.DataFrame(records)

# Ensure both classes are reasonably represented
print("Class balance:\n", df["Alzheimer"].value_counts(), sep="")

df.to_csv("data/alzheimer_training_data.csv", index=False)
print(f"\n✅ Generated {len(df)} synthetic patient records -> data/alzheimer_training_data.csv")
