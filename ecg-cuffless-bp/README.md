# ECG + Cuffless Blood Pressure Module

Part of [BioSense AI](../README.md). A low-cost module that records a single-lead **ECG** (AD8232) and a fingertip **PPG** (MAX30102) on one **ESP32**, and computes heart rate, RR interval, SpO₂, **pulse arrival time (PAT)** and a PAT-based **cuffless blood-pressure estimate** in Python.

> [!IMPORTANT]
> Educational prototype, not a medical device. The BP estimate needs a one-time calibration with a cuff for each person; without it, every BP value is labelled "uncalibrated".

## Status (30 Nov 2026)

| | |
|---|---|
| Hardware | Working: ESP32 + AD8232 + MAX30102, firmware V3 |
| Repeatability at rest | 5 × 30 s: HR 83.5 ± 0.7 BPM, PAT 241.6 ± 2.2 ms, BP within ±1 mmHg |
| Accuracy | One cuff comparison on one person (29 Sep 2026): 127/83 vs cuff 129/91 mmHg, HR 81 vs 82 BPM. Not validated. |
| BP model | Population default (PAT 250 ms ↔ 120/80 mmHg; −500 / −250 mmHg per second of PAT) unless `bp_calibrate.py` was run with a cuff reading |
| Method on hospital data | UCI dataset, 2,043 ICU records with arterial-line BP: per-person calibration is required; after calibration PAT tracks BP changes in the right direction but weakly (r ≈ −0.26); the default slopes look ~2.5× too steep. Details: [`DATASET_RESULTS.md`](BP_Project/analysis/DATASET_RESULTS.md) |

## How it works

```
Electrodes -> AD8232 -> ESP32 GPIO34 --+
                                       +-- 250 lines/s over USB: t_ms,ecg,ir,red,lo
Fingertip -> MAX30102 -> I2C -> ESP32 -+
                                       |
          Python (BP_Project/bp_core.py, one shared pipeline)
            ECG  -> R peaks (Pan-Tompkins style) -> heart rate, RR
            PPG  -> inverted IR, 0.5-8 Hz -> steepest upstroke of each pulse
            PAT  = R peak -> next PPG upstroke (100-500 ms), sub-sample timing, median
            BP   = linear PAT model around a calibration point
            SpO2 = red/IR ratio of ratios (Maxim curve, uncalibrated)
```

Shorter PAT means stiffer arteries and higher blood pressure.

Quality checks run on every recording: sampling rate, ECG clipping, electrodes off, irregular beat intervals, ECG vs PPG heart-rate disagreement, and a missing or frozen MAX30102. By default the dashboard still shows every value and marks the unreliable ones **[LOW QUALITY]**; `python AI_BP_Dashboard.py --strict` hides them instead. Nothing is ever replaced by a default value.

## Hardware and wiring

| Part | Pin | ESP32 |
|---|---|---|
| AD8232 | OUTPUT / LO+ / LO− | GPIO34 / GPIO18 / GPIO19 |
| AD8232 | 3.3V / GND | 3V3 / GND (leave SDN unconnected) |
| MAX30102 | SDA / SCL | GPIO21 / GPIO22 |
| MAX30102 | VIN / GND | 3V3 / GND |

Electrodes: RA below the right collarbone, LA below the left collarbone, RL on the right lower abdomen. The RL electrode cancels mains hum, so keep it attached.

Firmware (Arduino IDE, board "ESP32 Dev Module", library "SparkFun MAX3010x Pulse and Proximity Sensor Library"):

| Version | File | Notes |
|---|---|---|
| **V3 (current)** | [`arduinocodes/ecg_ppg_bp_v3/ecg_ppg_bp_v3.ino`](arduinocodes/ecg_ppg_bp_v3/ecg_ppg_bp_v3.ino) | No MAX30102 averaging: a fresh PPG value every 2.5 ms; sensor start-up retried |
| V2 | [`arduinocodes/ecg_ppg_bp/ecg_ppg_bp.ino`](arduinocodes/ecg_ppg_bp/ecg_ppg_bp.ino) | Used for the 29 Sep cuff comparison. Its 4-sample averaging adds about 15 ms to every PAT; `bp_core.py` detects the firmware and corrects for it |

Both stream the same line format at 115200 baud, so every Python script works with either version.

## Run it (Windows)

Close the Arduino IDE Serial Monitor first: only one program can use the port. The scripts restart the ESP32 when they start.

```
cd BP_Project
pip install -r requirements.txt
python hardware_check.py --port COM3      # 15 s self-test (use your ESP32's COM port)
python live_monitor.py --port COM3        # live graphs, 30 s recording, then the dashboard
python AI_BP_Dashboard.py                 # re-open the newest recording
python bp_calibrate.py --sys 118 --dia 76 # optional: calibrate with your own cuff reading
```

Recordings are saved in `BP_Project/recordings/`, and each dashboard run adds a line to `BP_Project/BP_Report_v2.csv`. The default port in the scripts is COM4.

## Files

| Path | What it is |
|---|---|
| [`BP_Project/bp_core.py`](BP_Project/bp_core.py) | The shared signal-processing pipeline: loading, filters, R peaks, PPG upstrokes, PAT, SpO₂, BP model, quality checks |
| [`BP_Project/live_monitor.py`](BP_Project/live_monitor.py) | Live ECG + PPG view with live values, 30 s recording |
| [`BP_Project/AI_BP_Dashboard.py`](BP_Project/AI_BP_Dashboard.py) | Final dashboard: ECG and PPG plots, result box, list of checks |
| [`BP_Project/hardware_check.py`](BP_Project/hardware_check.py) | 15 s self-test of the ESP32, AD8232 and MAX30102 with fault diagnosis |
| [`BP_Project/bp_calibrate.py`](BP_Project/bp_calibrate.py) | One-time per-person calibration with a cuff reading |
| [`BP_Project/BP_dataset_v2.m`](BP_Project/BP_dataset_v2.m), [`BP_model_training_v2.m`](BP_Project/BP_model_training_v2.m) | MATLAB: feature dataset from the UCI data with the same PAT method, and a model trained and tested on separate records |
| [`BP_Project/DATASET.md`](BP_Project/DATASET.md) | How to download the UCI dataset (not included) |
| [`BP_Project/analysis/`](BP_Project/analysis) | Dataset evaluation, timing check, firmware V3/V2 comparison and repeatability scripts, with results in `analysis/results/` |

## Not in this repository

- **Raw physiological recordings** (`BP_Project/recordings/`): they are personal data and stay private. The analysis scripts that read them (`ab_analyse.py`, `repeatability_20261130.py`) document how the reported numbers were produced.
- **`Part_1.mat`** (851 MB, over GitHub's 100 MB limit): the public UCI dataset. Download it as described in [`DATASET.md`](BP_Project/DATASET.md).
- **`bp_calibration.json`**: created by `bp_calibrate.py`; it contains a personal cuff reading.
- **The trained MATLAB model** (47 MB): rebuild it with `BP_model_training_v2.m`.

## Limitations

- BP accuracy rests on one cuff comparison on one person; it is not a validation study.
- Without calibration, the BP value is a population default, and the hospital-data analysis shows that PAT alone cannot tell one person's BP from another's.
- The default PAT slopes are probably too steep; they should be fitted from the prototype's own data with a cuff (rest, exercise, recovery).
- SpO₂ uses the generic Maxim calibration curve and is not calibrated for this sensor or enclosure.
- The fingertip PPG is sensitive to movement and finger pressure; the quality checks flag such recordings rather than correct them.

The first version of this module, before these fixes, is kept for history in [`../legacy/ECG_BP_Module`](../legacy/ECG_BP_Module).
