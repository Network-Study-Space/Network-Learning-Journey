# WiMAP: Static & Dynamic Indoor Access Point Localization

A comprehensive Python implementation, experimental validation, and real-time tracking extension of the **WiMAP** (*Where is My Access Point*) algorithm for indoor Wi-Fi Access Point localization using Received Signal Strength Indicator (**RSSI**) measurements.

---

## 📌 Project Overview
Locating unauthorized or rogue Access Points (APs) in unknown indoor environments is a critical challenge in wireless network security. Traditional geometric algorithms like **Centroid** suffer from high localization errors due to multipath propagation, shadowing, and wall attenuation in distant measurements.

This repository bridges academic research with practical network security automation across **two main phases**:
1. **Static AP Localization (Core Paper Implementation):** Automates path-loss modeling and benchmarks the **WiMAP (Top 20% strongest RSSI filtering)** algorithm against the standard **Centroid** method using both synthetic test data and real indoor floor-plan measurements.
2. **Dynamic Rogue AP Radar (Proposed Extension):** Extends the WiMAP concept to track a **moving Rogue Access Point** in real time. By simulating crowdsourced telemetry from mobile devices inside a building and applying a sliding time-window approach, the radar continuously updates and visualizes the attacker's trajectory.

---

## ✨ Key Features
* **Path-Loss Modeling:** Computes linear regression between RSSI and `10 * log10(d)` to extract reference signal power (**RSSI at 1m**), propagation exponent (**n**), and shadowing standard deviation (**σ**).
* **Throughput Analysis:** Evaluates Wi-Fi link data rate degradation over indoor distances.
* **Algorithm Benchmarking:** Compares **WiMAP (Top 20%)** against the standard **Centroid** localization method in terms of  error rate (in meters).
* **2D Static & Dynamic Visualization:** Generates indoor heatmaps for static AP localization and an animated live-tracking radar for moving Rogue APs.

---

## 📂 Repository Structure
* `data/`
  * `sample_data.csv`: Synthetic dataset used to validate the core mathematical pipeline.
  * `real_house_data.csv`: Real indoor Wi-Fi RSSI and Data Rate measurements collected across a single-story floor plan.
* `src/`
  * `1_static_wimap.py`: Core script for path-loss linear regression, Centroid vs. WiMAP benchmarking, and 2D static indoor mapping.
  * `2_dynamic_live_radar.py`: Interactive real-time radar simulation tracking a moving Rogue AP via crowdsourced building devices.
* `results/`
  * `signal_analysis.png`: Path-loss linear regression and Data Rate vs. Distance plots.
  * `indoor_map.png`: 2D indoor floor plan comparing actual, WiMAP, and Centroid router positions.
  * `live_radar_final.png` & `live_radar_demo.mp4`: Visual snapshot and screen recording of the live animated Rogue AP radar.

---

## 🚀 How to Run
1. **Install required dependencies:**
   ```bash
   py -m pip install pandas numpy matplotlib
   ```
2. **Run Part 1 (Static AP Localization & Signal Analysis):**
   ```bash
   python py src/1_static_wimap.py
   ```
3. **Run Part 2 (Dynamic Live Rogue AP Radar):**
   ```bash
   python py src/2_dynamic_wimap_tracker.py
   ```

---

* **Download Only This Project (`WiMAP-Project`):** [Click here to download ZIP directly](https://download-directory.github.io/?url=https://github.com/Network-Study-Space/Network-Learning-Journey/tree/main/WiMAP-Project)



## 🙏 Acknowledgment & Academic Reference
This project was developed as part of the Wireless Networks course under the supervision and guidance of **Prof. Fahed Awad** (Jordan University of Science and Technology - JUST), building upon his original research paper:

* **Prof. Fahed Awad**, Deema Abu-Hussien, Wala' Al-Quran, and Bayan Taani, *"WiMAP: Where is my access point?"*, 2016 7th International Conference on Information and Communication Systems (ICICS), Irbid, Jordan, 2016.
