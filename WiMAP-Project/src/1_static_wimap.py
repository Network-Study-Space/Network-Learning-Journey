import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Create results folder automatically if it doesn't exist
os.makedirs("results", exist_ok=True)

# =========================================================
# STEP 1: Load Data & Calculate Actual Euclidean Distance (d)
# =========================================================
# Make sure sample_data.csv is inside the 'data' folder
data = pd.read_csv("data/sample_data.csv")

# Actual Router Coordinates (Center of the 20m x 10m test area)
actual_x, actual_y = 10.0, 5.0
house_width, house_height = 20.0, 10.0


data["d"] = np.sqrt((data["x"] - actual_x)**2 + (data["y"] - actual_y)**2)

print("\n--- STEP 1: DATA & CALCULATED DISTANCES ---")
print(data)

# =========================================================
# STEP 2: Path-Loss Linear Regression Analysis (Part 2)
# =========================================================
valid_data = data[data["d"] > 0].copy()
valid_data["log_d"] = 10 * np.log10(valid_data["d"])

# Linear fit: RSSI = m * (10 * log10(d)) + c
m, c = np.polyfit(valid_data["log_d"], valid_data["RSSI"], 1)

rssi_1m = c                  # Reference RSSI at 1 meter
path_loss_exp = -m           # Propagation Exponent (n)
predicted_rssi = m * valid_data["log_d"] + c
std_dev = np.std(valid_data["RSSI"] - predicted_rssi)  # Standard Deviation (Sigma)

# =========================================================
# STEP 3: Localization Algorithms: Centroid vs. WiMAP (Part 4)
# =========================================================
# A) Traditional Centroid Algorithm (All points)
centroid_x = data["x"].mean()
centroid_y = data["y"].mean()
centroid_error = np.sqrt((centroid_x - actual_x)**2 + (centroid_y - actual_y)**2)

# B) WiMAP Algorithm (Top 20% Strongest RSSI Points)
sorted_data = data.sort_values(by="RSSI", ascending=False)
top_n = int(np.ceil(len(data) * 0.20))
top_20_points = sorted_data.head(top_n)

wimap_x = top_20_points["x"].mean()
wimap_y = top_20_points["y"].mean()
wimap_error = np.sqrt((wimap_x - actual_x)**2 + (wimap_y - actual_y)**2)

# =========================================================
# PRINT FINAL REPORT SUMMARY
# =========================================================
print("\n" + "=" * 55)
print("       WiMAP INDOOR LOCALIZATION & SIGNAL ANALYSIS")
print("=" * 55)
print(f"Linear Fit Equation   : RSSI = {m:.2f} * 10log10(d) + ({c:.2f})")
print(f"RSSI at 1m (c)        : {rssi_1m:.2f} dBm")
print(f"Propagation Exp (n)   : {path_loss_exp:.2f}")
print(f"Std Deviation (Sigma) : {std_dev:.2f} dB")
print("-" * 55)
print(f"Actual Router Location: ({actual_x:.2f}, {actual_y:.2f})")
print(f"Centroid Estimation   : ({centroid_x:.2f}, {centroid_y:.2f}) | Error Rate: {centroid_error:.2f} m")
print(f"WiMAP (Top 20%) Est.  : ({wimap_x:.2f}, {wimap_y:.2f}) | Error Rate: {wimap_error:.2f} m")
print("=" * 55)

# =========================================================
# GENERATE & SAVE PLOTS
# =========================================================
# Plot 1: Signal Path-Loss & Data Rate vs. Distance
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

ax1.scatter(valid_data["log_d"], valid_data["RSSI"], color="blue", label="Measured RSSI")
ax1.plot(valid_data["log_d"], predicted_rssi, color="red", label=f"Linear Fit (n={path_loss_exp:.2f})")
ax1.set_title("RSSI vs. 10*log10(d)")
ax1.set_xlabel("10 * log10(d)")
ax1.set_ylabel("RSSI (dBm)")
ax1.grid(True, linestyle="--", alpha=0.6)
ax1.legend()

ax2.scatter(data["d"], data["Data_Rate"], color="green")
ax2.plot(data["d"], data["Data_Rate"], color="green", linestyle="--", alpha=0.5)
ax2.set_title("Data Rate vs. Distance (d)")
ax2.set_xlabel("Distance d (meters)")
ax2.set_ylabel("Data Rate (Mbps)")
ax2.grid(True, linestyle="--", alpha=0.6)

plt.tight_layout()
plt.savefig("results/signal_analysis.png", dpi=300)
plt.show()

# Plot 2: 2D Indoor House Map & Localization Comparison
plt.figure(figsize=(10, 5))

scatter = plt.scatter(data["x"], data["y"], c=data["RSSI"], cmap="coolwarm", s=100, edgecolors="black", label="Measurement Points")
plt.colorbar(scatter, label="RSSI (dBm)")

plt.scatter(top_20_points["x"], top_20_points["y"], s=260, facecolors="none", edgecolors="green", linewidths=2, label="WiMAP Top 20% Selected")
plt.scatter(actual_x, actual_y, color="gold", marker="*", s=350, edgecolors="black", label="Actual Router")
plt.scatter(wimap_x, wimap_y, color="blue", marker="D", s=150, edgecolors="white", label=f"WiMAP Estimated (Err: {wimap_error:.2f}m)")
plt.scatter(centroid_x, centroid_y, color="gray", marker="s", s=120, edgecolors="black", label=f"Centroid Estimated (Err: {centroid_error:.2f}m)")

plt.xlim(0, house_width)
plt.ylim(0, house_height)
plt.title("Indoor Floor Plan & WiMAP Access Point Localization")
plt.xlabel("X Coordinate (meters)")
plt.ylabel("Y Coordinate (meters)")
plt.grid(True, linestyle="--", alpha=0.6)
plt.legend(loc="upper right")

plt.tight_layout()
plt.savefig("results/indoor_map.png", dpi=300)
plt.show()
