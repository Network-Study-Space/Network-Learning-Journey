# WiMAP: Indoor Access Point Localization & RF Signal Analysis

A Python implementation and experimental validation of the **WiMAP** (*Where is My Access Point*) algorithm for indoor Wi-Fi router localization using Received Signal Strength Indicator (**RSSI**) measurements.

## 📌 Project Overview
Locating unauthorized or rogue Access Points (APs) in unknown indoor environments is critical for wireless network security. Traditional geometric algorithms like **Centroid** suffer from high localization errors due to multipath propagation and wall attenuation in distant measurements. 

This project implements the **WiMAP** approach, which filters out noisy distant signals by selecting only the **top 20% strongest RSSI measurements** to accurately estimate the Access Point's coordinates with minimal computational overhead.

## 🛠️ Features
* **Path-Loss Modeling:** Computes linear regression between RSSI and `10 * log10(d)` to extract reference signal power (**RSSI at 1m**), propagation exponent (**n**), and shadowing standard deviation (**σ**).
* **Throughput Analysis:** Evaluates Wi-Fi link data rate degradation over indoor distances.
* **Algorithm Comparison:** Benchmarks **WiMAP (Top 20%)** against the standard **Centroid** localization method in terms of Euclidean error rate (in meters).
* **2D Spatial Visualization:** Generates an indoor heatmap plotting measurement points, selected top 20% nodes, actual AP position, and estimated positions.


## 📂 Repository Structure
* `data/`: Contains indoor Wi-Fi RSSI and Data Rate measurement datasets (`.csv`).
* `src/wimap_localization.py`: Main Python script for signal modeling, localization, and plotting.
* `results/`: Auto-generated high-resolution signal curves and 2D indoor localization maps.
* `report/`: Academic paper summary and experimental analysis report.

## 🚀 How to Run
1. Install required dependencies:
   ```bash
   pip install pandas numpy matplotlib
   ```
2. Run the localization script from the root directory:
   ```bash
   python src/wimap_localization.py
   ```

## 🙏📚 Acknowledgment & Academic Reference
This project was developed as part of the Wireless Networks course under the supervision and guidance of **Prof. Fahed Awad** (Jordan University of Science and Technology - JUST), the lead author of the original WiMAP research paper:

* **Prof. Fahed Awad**, Deema Abu-Hussien
, Wala’ Al-Qur’an
, Bayan Ta’ani *"WiMAP: Where is my access point?"*, 2016 7th International Conference on Information and Communication Systems (ICICS), Irbid, Jordan, 2016.
