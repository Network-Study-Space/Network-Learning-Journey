import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# =========================================================
# 1. إعدادات المبنى والرادار الحي
# =========================================================
np.random.seed(42)
building_width, building_height = 30.0, 20.0
num_devices = 20
time_steps = 12  # زيادة المحطات إلى 12 لجعل الحركة أنعم وأطول

# مسار حركة المهاجم (Rogue AP) عبر المبنى
actual_path_x = np.linspace(3, 27, time_steps)
actual_path_y = 10 + 5 * np.sin(np.linspace(0, 1.5 * np.pi, time_steps))

def get_live_building_data(ap_x, ap_y):
    dev_x = np.random.uniform(0, building_width, num_devices)
    dev_y = np.random.uniform(0, building_height, num_devices)
    distances = np.maximum(np.sqrt((dev_x - ap_x)**2 + (dev_y - ap_y)**2), 0.5)
    noise = np.random.normal(0, 2.0, num_devices)
    rssi = -35 - 30 * np.log10(distances) + noise
    return pd.DataFrame({"Device_X": dev_x, "Device_Y": dev_y, "RSSI": rssi})

# =========================================================
# 2. تفعيل وضع الحركة الحية (Interactive Animation Mode)
# =========================================================
plt.ion()  # تشغيل الوضع التفاعلي للرسم الحي
fig, ax = plt.subplots(figsize=(10, 6))

est_path_x, est_path_y = [], []

for t in range(time_steps):
    true_x, true_y = actual_path_x[t], actual_path_y[t]
    
    # أ) استقبال الإشارات الحية من الهواتف الآن
    live_data = get_live_building_data(true_x, true_y)
    
    # ب) تطبيق WiMAP (أقوى 20%)
    top_n = int(np.ceil(len(live_data) * 0.20))
    top_20 = live_data.sort_values(by="RSSI", ascending=False).head(top_n)
    pred_x, pred_y = top_20["Device_X"].mean(), top_20["Device_Y"].mean()
    
    est_path_x.append(pred_x)
    est_path_y.append(pred_y)
    err = np.sqrt((pred_x - true_x)**2 + (pred_y - true_y)**2)
    
    # ج) تحديث شاشة الرادار لحظة بلحظة
    ax.clear()  # مسح الإطار السابق لرسم الحركة الجديدة
    
    # رسم هواتف المبنى كنقاط رمادية خفيفة وأقوى 20% باللون الأخضر
    ax.scatter(live_data["Device_X"], live_data["Device_Y"], color="lightgray", s=40, label="Active Phones")
    ax.scatter(top_20["Device_X"], top_20["Device_Y"], color="limegreen", s=80, edgecolors="black", label="Top 20% Strongest Signals")
    
    # رسم المسار السابق حتى اللحظة الحالية
    ax.plot(actual_path_x[:t+1], actual_path_y[:t+1], color="gold", linewidth=2, alpha=0.7)
    ax.plot(est_path_x, est_path_y, color="blue", linestyle="--", linewidth=2, alpha=0.7)
    
    # رسم الموقع الحالي للمهاجم (نجمة) وموقع الرادار المكتشف (معين أزرق)
    ax.scatter(true_x, true_y, color="gold", marker="*", s=400, edgecolors="black", zorder=5, label="Rogue AP (Current Pos)")
    ax.scatter(pred_x, pred_y, color="blue", marker="D", s=180, edgecolors="white", zorder=5, label="WiMAP Radar Estimate")
    
    ax.set_xlim(0, building_width)
    ax.set_ylim(0, building_height)
    ax.set_title(f"LIVE RADAR TRACKING | Time Step: T={t+1}/{time_steps} | Current Error: {err:.2f}m", fontsize=12, fontweight="bold")
    ax.set_xlabel("Building Length X (meters)")
    ax.set_ylabel("Building Width Y (meters)")
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend(loc="upper right", fontsize=8)
    
    plt.pause(0.8)  # التوقف 0.8 ثانية بين كل خطوة

plt.ioff()  # stop
plt.savefig("results/live_radar_final.png", dpi=300)
plt.show()
