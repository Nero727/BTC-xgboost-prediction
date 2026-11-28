import os
import json

# Path to your flat feather files
data_dir = r"C:\Users\walte\OneDrive\Dokumente\Project_XGBoost\BTC-xgboost-prediction\NFI5MOHO_WIP\NFI\user_data\data_binance"

# Where to save the pairs file
out_dir = r"C:\Users\walte\OneDrive\Dokumente\Project_XGBoost\BTC-xgboost-prediction\NFI5MOHO_WIP\NFI\user_data\data\binance"
os.makedirs(out_dir, exist_ok=True)
out_file = os.path.join(out_dir, "pairs_usdc.json")

pairs = []

# Only take 5m files (1h will duplicate otherwise)
for fname in os.listdir(data_dir):
    if fname.endswith("-5m.feather"):
        # Example: 1000CAT_USDC-5m.feather → 1000CAT/USDC
        base = fname.replace("-5m.feather", "")
        if "_" in base:
            parts = base.split("_")
            if len(parts) == 2:
                pair = f"{parts[0]}/{parts[1]}"
                pairs.append(pair)

pairs = sorted(set(pairs))

# Save as JSON array
with open(out_file, "w", encoding="utf-8") as f:
    json.dump(pairs, f, indent=4)

print(f"✅ Wrote {len(pairs)} pairs to {out_file}")
