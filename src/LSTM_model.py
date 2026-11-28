import pandas as pd
import numpy as np
import os
import matplotlib.pyplot as plt
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import mean_squared_error
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, 'data', 'raw', 'BTC_USDT_Daily_5Years.xlsx')

# === Parameters ===
LAG_DAYS = 14  # Use 14 past days
TARGET = 'Return'  # Predict next-day return

# === Load and preprocess data ===
df = pd.read_excel(DATA_PATH)
df = df[['Date', 'Close']].copy()
df['Date'] = pd.to_datetime(df['Date'])
df.set_index('Date', inplace=True)

# Compute return (in %)
df['Return'] = df['Close'].pct_change() * 100

# Drop missing values
df.dropna(inplace=True)

# Normalize features
scaler = MinMaxScaler()
scaled = scaler.fit_transform(df[[TARGET]])

# === Create sequences ===
def create_sequences(data, lag):
    X, y = [], []
    for i in range(lag, len(data) - 1):
        X.append(data[i - lag:i])
        y.append(data[i + 1])
    return np.array(X), np.array(y)

X, y = create_sequences(scaled, LAG_DAYS)

# === Train/test split ===
split = int(len(X) * 0.8)
X_train, X_test = X[:split], X[split:]
y_train, y_test = y[:split], y[split:]

# === Build LSTM model ===
model = Sequential()
model.add(LSTM(units=50, return_sequences=True, input_shape=(X_train.shape[1], 1)))
model.add(Dropout(0.2))
model.add(LSTM(units=50))
model.add(Dropout(0.2))
model.add(Dense(1))

model.compile(optimizer='adam', loss='mean_squared_error')
model.fit(X_train, y_train, epochs=50, batch_size=32, validation_data=(X_test, y_test), verbose=1)

# === Predict ===
predicted = model.predict(X_test)
predicted_inverse = scaler.inverse_transform(predicted)
actual_inverse = scaler.inverse_transform(y_test)

# === Evaluation ===
rmse = np.sqrt(mean_squared_error(actual_inverse, predicted_inverse))
print(f"✅ Test RMSE: {rmse:.4f}")

# === Plot ===
plt.figure(figsize=(14, 5))
plt.plot(actual_inverse, label='Actual Return')
plt.plot(predicted_inverse, label='Predicted Return')
plt.title('LSTM - Actual vs Predicted Next-Day Return')
plt.xlabel('Days')
plt.ylabel('Return (%)')
plt.legend()
plt.tight_layout()
plt.show()
