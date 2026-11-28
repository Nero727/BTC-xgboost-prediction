import os
import shutil

base = "user_data/data_freq"
exchange = "binance"

for file in os.listdir(base):
    if file.endswith(".feather"):
        if "-5m" in file:
            target_dir = os.path.join(base, exchange, "5m")
        elif "-1h" in file:
            target_dir = os.path.join(base, exchange, "1h")
        else:
            continue

        os.makedirs(target_dir, exist_ok=True)
        shutil.move(os.path.join(base, file), os.path.join(target_dir, file))

print("✅ Files reorganized into exchange/timeframe folders")
