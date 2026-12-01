<div align="center">

<img src="assets/biosense-ai-cover.png" alt="BioSense AI kiosk concept design" width="280">

# BioSense AI

### AI-Assisted Preventive Health Screening Kiosk

**Many health readings → one AI analysis → one personalised screening report**

Engineering project · Department of Electrical & Electronic Engineering · Ahsanullah University of Science and Technology (AUST)

[Project report (PDF)](docs/report/BioSense-AI_Project-Report.pdf) · [Slides (PDF)](docs/presentation/BioSense-AI_Presentation.pdf) · [Leaflet](#documents) · [Demo video](media/videos/01_ecg-ppg-live-recording-to-dashboard.mp4) · [ECG + cuffless BP code](ecg-cuffless-bp)

</div>

> [!IMPORTANT]
> BioSense AI is a student prototype for **preliminary health screening**. It is not a certified medical device and it does not diagnose disease. The AI does not replace a doctor: it is a screening layer that turns many measurements into one understandable summary.

## Contents

- [Why BioSense AI](#why-biosense-ai)
- [Project report](#project-report)
- [What it measures](#what-it-measures)
- [How it works](#how-it-works)
- [The BioSense AI engine](#the-biosense-ai-engine)
- [Cuffless blood pressure (ECG + PPG)](#cuffless-blood-pressure-ecg--ppg)
- [Results](#results)
- [Engineering lessons](#engineering-lessons)
- [Photos and videos](#photos-and-videos)
- [Showcase Day](#showcase-day)
- [Visitors Try BioSense AI](#visitors-try-biosense-ai)
- [Documents](#documents)
- [Repository structure](#repository-structure)
- [Run the ECG + cuffless BP module](#run-the-ecg--cuffless-bp-module)
- [Roadmap](#roadmap)
- [Team](#team)
- [License](#license)

## Why BioSense AI

In many rural and semi-urban communities of Bangladesh, even a basic check-up can mean a long trip. Screening equipment is often not available locally, trained staff may not be on hand, and regular check-ups can be hard to afford.

BioSense AI explores a self-service approach: one guided kiosk that takes the measurements, analyses all of them together with AI, and gives the person one easy-to-read screening report, with an option to consult a doctor by video.

## Project report

**[BioSense AI project report (PDF, 29 pages)](docs/report/BioSense-AI_Project-Report.pdf)**: the final engineering report of the whole project.

It covers the system architecture and screening workflow, the hardware and firmware, the signal processing for every measurement, the face and body analysis, the AI summary and its data-quality safeguards, the Raspberry Pi 5 integration, the results and their limitations, and ethics and privacy.

## What it measures

| Measurement | Method | Hardware |
|---|---|---|
| Height | Two overhead sonar (ultrasonic) sensors at a known height; both readings must agree | 2 × HC-SR04 |
| Weight | Four-load-cell platform | 4 load cells + HX711 (24-bit ADC) |
| BMI | Weight ÷ height² | – |
| Body temperature | Non-contact infrared, forehead skin temperature | MLX90614 |
| Heart rate and SpO₂ | Fingertip photoplethysmography (PPG), red + infrared light | MAX30102 |
| ECG | Live single-lead waveform from three chest electrodes | AD8232 |
| Blood pressure | **Cuffless estimate** from the pulse arrival time between ECG and PPG; an upper-arm cuff is the reference for optional per-person calibration | AD8232 + MAX30102 |
| Body composition | Bioelectrical impedance analysis (BIA) through hand electrodes: body fat and muscle mass | BIA electrodes |
| Face analysis | Facial landmarks, symmetry and movement, eyes and fatigue, skin and colour indicators | USB webcam · YuNet, LBF landmarks, MediaPipe Face Mesh and Iris |
| Body and posture | Posture and alignment, joint angles, gait, sit-to-stand, squat and balance | Same webcam · BlazePose, RTMPose |

## How it works

### One guided journey

| # | Step | What happens |
|---|---|---|
| 1 | Start | Enter basic information on the touchscreen |
| 2 | Height + weight | Automatic measurement and BMI |
| 3 | Vital signs | Temperature, SpO₂, heart rate |
| 4 | ECG | Live acquisition and recording |
| 5 | Blood pressure | Cuffless estimate from ECG + PPG timing |
| 6 | BIA | Body composition |
| 7 | Camera | Face and body analysis |
| 8 | AI | All results analysed together |
| 9 | Report | Personalised screening summary |
| 10 | Doctor\* | Optional video consultation |

\* In development

The kiosk guides the person step by step, so each measurement is taken in a controlled way and not every subsystem has to run at full load at the same time.

### System architecture

```mermaid
flowchart LR
    subgraph ESP1["ESP32 (1): kiosk sensors"]
        US["2 × HC-SR04 sonar<br/>height"]
        LC["4 load cells + HX711<br/>weight"]
        TMP["MLX90614<br/>temperature"]
    end
    subgraph ESP2["ESP32 (2): heart signals"]
        ECG["AD8232<br/>ECG"]
        PPG["MAX30102<br/>PPG, heart rate, SpO₂"]
    end
    BIA["BIA module<br/>body composition"]
    CAM["USB webcam<br/>face and body"]
    ESP1 -->|"USB serial"| PI["Raspberry Pi 5<br/>kiosk server, signal processing,<br/>face and body analysis"]
    ESP2 -->|"USB serial"| PI
    BIA --> PI
    CAM --> PI
    PI --> UI["Browser kiosk<br/>guided screening"]
    PI -->|"de-identified record"| GEM["Google Gemini<br/>AI summary"]
    GEM --> RES["Results screen<br/>measurements + AI summary"]
    UI --> RES
    RES -.-> DOC["Doctor consultation<br/>(in development)"]
```

Two ESP32 boards are used because the ECG must be sampled on a fixed schedule that the ultrasonic height measurement would disturb, and both need the same input pins.

## The BioSense AI engine

After the measurements, every reading goes into one screening record together with its data-quality status. **Google Gemini** then analyses all the readings **together** and writes one plain-language screening summary.

| Input stream | Contents |
|---|---|
| Physiological | Height, weight, BMI, temperature, heart rate, SpO₂, ECG, blood pressure, body composition |
| Face | Screening indicators from facial landmarks: symmetry, eyes, fatigue, skin |
| Body | Posture, alignment, joint angles and movement tests |

How the summary is kept safe and honest:

1. **De-identification:** only age and sex are sent with the measurements; name, phone number and session ID are removed and checked again before sending.
2. **Quality labels:** every value carries its status (measured, low quality, estimated, uncalibrated or unavailable), so a missing or poor value is never treated as normal.
3. **Structured request:** the model returns fixed fields as JSON.
4. **Output filtering:** diagnoses, medication doses and any value that was not measured are removed.
5. **Display:** an "AI analysis" tab shows the summary, observations, points needing attention, recommendations, missing data and limitations, under a fixed disclaimer.

The results can be shared with a doctor; in the prototype this is done manually, and a consultation from the kiosk is in development.

> [!NOTE]
> The AI is a screening and decision-support layer. It does not diagnose disease; the doctor remains the clinical decision-maker.

## Cuffless blood pressure (ECG + PPG)

One of the biggest parts of the project is estimating blood pressure **without an inflatable cuff**, from the timing between two signals:

- the **ECG R peak** marks the heart's electrical trigger,
- the **PPG upstroke** marks the pulse arriving at the fingertip,
- the delay between them is the **pulse arrival time (PAT)**. Higher blood pressure → stiffer arteries → faster pulse wave → shorter PAT.

```mermaid
flowchart TD
    EL["Three chest electrodes"] --> AD["AD8232 ECG front end"]
    FI["Fingertip"] --> MX["MAX30102 PPG<br/>red + infrared"]
    AD --> ESP["ESP32<br/>fixed 250 Hz clock, non-blocking sensor reads"]
    MX --> ESP
    ESP -->|"USB serial: t_ms, ecg, ir, red, lo"| CORE["Python pipeline: bp_core.py"]
    CORE --> R["ECG: band-pass filter and Pan-Tompkins-style R peaks<br/>heart rate, RR interval"]
    CORE --> P["PPG: inverted IR signal, 0.5–8 Hz<br/>steepest upstroke of each pulse"]
    CORE --> O["SpO₂: red / IR ratio of ratios"]
    R --> PAT["PAT = R peak → next PPG upstroke<br/>100–500 ms window, sub-sample timing, median of beats"]
    P --> PAT
    PAT --> BP["BP = linear PAT model<br/>one-time per-person cuff calibration"]
    BP --> Q["Quality checks<br/>LOW QUALITY labels instead of default values"]
    O --> Q
    Q --> DB["Dashboard: ECG + PPG plots, results, checks"]
```

Design points:

- one shared processing pipeline ([`bp_core.py`](ecg-cuffless-bp/BP_Project/bp_core.py)) for the live monitor, the dashboard and the calibration tool,
- the sampling rate is measured from the timestamps, never assumed,
- sub-sample timing of the R peak and the PPG upstroke (one sample at 250 Hz is 4 ms),
- one-time per-person calibration with a cuff reading ([`bp_calibrate.py`](ecg-cuffless-bp/BP_Project/bp_calibrate.py)),
- quality checks for the sampling rate, ECG clipping, loose electrodes, irregular beats and a missing or frozen PPG sensor: a reading from a poor signal is labelled **LOW QUALITY** or withheld, never replaced with a default value.

Full technical details, wiring and commands: [`ecg-cuffless-bp/`](ecg-cuffless-bp).

## Results

### Whole system (from the project report)

- A complete screening runs end to end on the Raspberry Pi 5.
- Face analysis ran at 27–30 frames per second on the development laptop, with a capture-quality score of 97–98 %.
- Switching the movement tests to RTMPose raised sit-to-stand tracking coverage from 14 % to 98 %.
- 2,449 of 2,450 automated software tests passed.

Full evaluation and limitations: [project report](docs/report/BioSense-AI_Project-Report.pdf).

### Side-by-side test with a digital cuff monitor (29 Sep 2026)

| Quantity | BioSense AI prototype | Digital cuff monitor |
|---|---|---|
| Heart rate (ECG) | 81 BPM (average RR 743 ms) | 82 BPM |
| Blood pressure | **127 / 83 mmHg** (uncalibrated estimate) | 129 / 91 mmHg |
| SpO₂ | 99 % | – |
| PAT | 236 ms (median of 30 beats) | – |

- Measured at the same sitting, with a 30 s recording and the default (uncalibrated) BP model.
- Systolic was within 2 mmHg of the cuff; diastolic read 8 mmHg low. Per-person calibration is expected to reduce that offset.
- This is one comparison on one person, not a validation study.

<p align="center"><img src="media/photos/01_cuff-comparison_overview.jpg" width="360" alt="BioSense AI dashboard next to a digital cuff monitor reading 129/91, pulse 82"></p>

### Repeatability at rest (30 Nov 2026)

Five back-to-back 30 s recordings with firmware V3: heart rate 83.5 ± 0.7 BPM, PAT 241.6 ± 2.2 ms, and a BP estimate that stayed within ±1 mmHg.

### Showcase days

During the project showcase days, many visitors, including a lot of our seniors, tried BioSense AI themselves, and most of them got estimates close to their usual readings. This was informal feedback, not a controlled study.

### ECG screening app

An earlier ECG-only app ran a guided 20 s measurement and produced an ECG screening report: 89.4 BPM, average RR 671 ms, regular rhythm (RR variability 5.3 %) and good signal quality (slide 8 of the presentation; documentation in [`docs/ecg-cuffless-bp`](docs/ecg-cuffless-bp)).

### The PAT method on hospital data

The same PAT method was tested on the public UCI *Cuff-Less Blood Pressure Estimation* dataset: 2,043 ICU records with an arterial-line reference, cut into 16,593 windows of 30 s.

- Without calibration, PAT could not tell one person's blood pressure from another's.
- With one calibration per person, PAT moved in the right direction but only weakly (r ≈ −0.26 between the change in PAT and the change in systolic pressure).
- The prototype's default PAT slopes look about 2.5× too steep for that data.

Conclusion: per-person calibration stays essential, and the slopes should come from the prototype's own data. Full report: [`DATASET_RESULTS.md`](ecg-cuffless-bp/BP_Project/analysis/DATASET_RESULTS.md).

> [!NOTE]
> Slide 10 of the presentation ("ECG + PPG Fusion: MAP Prediction") shows an early MATLAB model that was built before a mix-up of the dataset's channels and labels was found. It is superseded by the corrected analysis above.

## Engineering lessons

The most important lesson of the ECG + BP module: **a reading that looks right is not always right.** Early versions kept showing plausible numbers close to 120/80. A full review traced them to these causes:

| Problem | Effect | Fix |
|---|---|---|
| Blocking MAX30102 reads in the first combined firmware | Real output was about 25 Hz instead of 250 Hz, so QRS complexes were missed | Fixed 250 Hz clock with non-blocking FIFO reads |
| Analysis code assumed a 1000 Hz sampling rate | Every filter and every time value was wrong | Sampling rate measured from the timestamps |
| PPG polarity inverted | Troughs were picked instead of pulses | Pulse waveform = inverted IR signal |
| Hidden default values (PAT fallback, SpO₂ clipping) | Plausible numbers even without a valid signal | No defaults: a value is measured, withheld or labelled LOW QUALITY |
| 50 Hz mains hum | AD8232 output saturated | Right-leg electrode attached, fresh gel pads, laptop on battery |
| MAX30102 sample averaging in firmware V2 | About 15 ms of extra delay in every PAT | Firmware V3 without averaging, plus sub-sample timing |
| Mixed-up dataset channels in the early MATLAB work | Invalid model results | Corrected v2 dataset and training scripts |

## Photos and videos

### Hardware

| | |
|:---:|:---:|
| <img src="media/photos/15_hardware_weight-platform-load-cells.jpg" width="300" alt="Underside of the weight platform with a load cell at each corner"> | <img src="media/photos/18_hardware_ecg-esp32-ad8232.jpg" width="300" alt="ESP32 and AD8232 ECG module on a breadboard with three electrodes"> |
| Weight platform: a load cell at each corner | ECG set-up: ESP32 + AD8232 with three electrodes |
| <img src="media/photos/16_hardware_hc-sr04-sonar-sensor.jpg" width="300" alt="HC-SR04 ultrasonic sonar sensor"> | <img src="media/photos/17_hardware_bar-load-cell.jpg" width="300" alt="Bar-type load cell"> |
| HC-SR04 sonar sensor for height (the kiosk uses two, mounted overhead) | Bar-type load cell tested while developing the weight platform |

### ECG and cuffless blood pressure

| | | |
|:---:|:---:|:---:|
| <img src="media/photos/01_cuff-comparison_overview.jpg" width="250" alt="Dashboard next to the digital cuff monitor"> | <img src="media/photos/05_cuff-comparison_close-up-1.jpg" width="250" alt="Close-up of the dashboard result and the cuff reading"> | <img src="media/photos/04_result-box_close-up.jpg" width="250" alt="Close-up of the measurement result box"> |
| Dashboard next to the digital cuff (129/91, pulse 82) | Estimate 127/83 next to the cuff reading | Result box: 81 BPM, SpO₂ 99 %, PAT 236 ms, 127/83 mmHg |

### Face analysis

| | |
|:---:|:---:|
| <img src="media/photos/09_face-detection_landmarks.jpg" width="400" alt="Real-time face detection with facial landmarks"> | <img src="media/photos/08_face-analysis_symmetry-eyes-fatigue.jpg" width="330" alt="Face analysis with symmetry, eye and fatigue indicators"> |
| Real-time face detection and facial landmarks (about 30 FPS) | Symmetry, eyes and fatigue (PERCLOS and blink rate) |
| <img src="media/photos/10_face-analysis_panel.jpg" width="400" alt="Face analysis panel with capture quality, symmetry, eye and skin indicators"> | <img src="media/photos/11_face-analysis_full-panel.jpg" width="400" alt="Full face analysis panel including experimental clinical indicators"> |
| Face analysis panel: capture quality, symmetry, eyes and skin | Full panel, with movement symmetry and experimental clinical indicators |

<p align="center"><img src="media/photos/12_face-detection_key-points-vs-landmarks.jpg" width="760" alt="Face detection with five key points and with full facial landmarks"><br><sub>Face detection with 5 key points (left) and with full facial landmarks (right)</sub></p>

<p align="center"><img src="media/photos/13_face-analysis_frontal-check.jpg" width="760" alt="A turned face is not scored; a frontal face gets the full analysis"><br><sub>A turned face is not scored (left); a frontal face gets the full analysis (right)</sub></p>

<p align="center"><img src="media/photos/14_kiosk-screen_face-analysis-step.jpg" width="560" alt="Kiosk screen guiding the face analysis step"><br><sub>Kiosk screen: the guided face analysis step (part 2 of 6, head movements)</sub></p>

All photos: [`media/photos`](media/photos)

### Videos

<a href="media/videos/01_ecg-ppg-live-recording-to-dashboard.mp4"><img src="assets/ecg-demo-video-preview.jpg" width="520" alt="Play the 38-second ECG + PPG demo video"></a>

- [Live ECG + PPG recording, then the final dashboard (38 s)](media/videos/01_ecg-ppg-live-recording-to-dashboard.mp4)
- [Cuff reading, then the dashboard (8 s)](media/videos/02_cuff-reading-and-dashboard.mp4)
- [Live monitor with no finger on the sensor: the ECG keeps running and the PPG is flagged (8 s)](media/videos/03_live-monitor_no-finger-detected.mp4)

## Showcase Day

BioSense AI was exhibited at **ElectraXhibit 2.0**, the EEE3100 project showcase and competition organised by the Department of EEE, AUST (Fall 25), on Tuesday, 29 September 2026, in the M. H. Khan Auditorium.

| | |
|:---:|:---:|
| <img src="media/showcase-day/01_electraxhibit-2.0-showcase-stage.jpg" width="300" alt="ElectraXhibit 2.0 EEE3100 project showcase stage at the M. H. Khan Auditorium, AUST"> | <img src="media/showcase-day/02_biosense-ai-x-banner-at-showcase.jpg" width="300" alt="BioSense AI banner at the showcase"> |
| ElectraXhibit 2.0: EEE3100 Project Showcase, M. H. Khan Auditorium, AUST | Our BioSense AI banner at the showcase |

| | |
|:---:|:---:|
| <img src="media/showcase-day/04_kiosk_sonar-sensors-and-webcam.jpg" width="300" alt="The kiosk column with the sonar height sensors at the top and the webcam"> | <img src="media/showcase-day/09_sonar-height-sensors.jpg" width="300" alt="Two HC-SR04 sonar sensors in the top panel of the kiosk"> |
| The kiosk: two sonar height sensors at the top and the webcam on the column | The two HC-SR04 sonar sensors in the top panel, for height |
| <img src="media/showcase-day/06_kiosk_webcam.jpg" width="300" alt="The kiosk webcam"> | <img src="media/showcase-day/05_kiosk_column-another-angle.jpg" width="300" alt="The kiosk column from another angle"> |
| The webcam for face and body analysis | The kiosk column from another angle |
| <img src="media/showcase-day/07_kiosk-base-and-demo-table.jpg" width="300" alt="The weight platform at the base of the kiosk next to the demo table"> | <img src="media/showcase-day/08_demo-table.jpg" width="300" alt="The demo table with the guided screening app and the ECG and cuffless BP dashboard"> |
| The weight platform at the base of the kiosk, next to our demo table | Our demo table: the guided screening app and the ECG + cuffless BP dashboard |

<p align="center"><img src="media/showcase-day/10_demo-table-top-view.jpg" width="640" alt="Top view of the demo table"><br><sub>Top view of our demo table: the kiosk app, the ECG + cuffless BP dashboard, the sensors and the electrodes</sub></p>

<a href="media/showcase-day/03_showcase-day-walkthrough.mp4"><img src="assets/showcase-day-video-preview.jpg" width="300" alt="Play the 42-second showcase day video"></a>

- [Showcase day walkthrough: the event, our banner, the kiosk and our demo table (42 s, with sound)](media/showcase-day/03_showcase-day-walkthrough.mp4)

## Visitors Try BioSense AI

At the showcase, two visitors stopped by our demo table, loved the prototype, and asked to measure their own ECG, blood pressure and SpO₂ with it. Each test used the ECG + cuffless BP module: ECG electrodes, a fingertip on the PPG sensor, a live recording, then the result screen.

<a href="media/visitor-tests/01_visitor-1_ecg-bp-spo2-test.mp4"><img src="assets/visitor-1-video-preview.jpg" width="300" alt="Play the 3-minute video of visitor 1's test"></a> <a href="media/visitor-tests/02_visitor-2_result-and-thumbs-up.mp4"><img src="assets/visitor-2-video-preview.jpg" width="300" alt="Play the 14-second video of visitor 2's result"></a>

- [Visitor 1: fitting the ECG electrodes, the live ECG + PPG recording and the result screen (3 min 19 s, with sound)](media/visitor-tests/01_visitor-1_ecg-bp-spo2-test.mp4)
- [Visitor 2: the result screen with heart rate, SpO₂, pulse arrival time and the cuffless BP estimate, then a thumbs-up (14 s, with sound)](media/visitor-tests/02_visitor-2_result-and-thumbs-up.mp4)

## Documents

| Document | Files |
|---|---|
| Project report (29 pages) | [PDF](docs/report/BioSense-AI_Project-Report.pdf) |
| Presentation (19 slides) | [PDF](docs/presentation/BioSense-AI_Presentation.pdf) · [PowerPoint](docs/presentation/BioSense-AI_Presentation.pptx) |
| Presenter notes (slide-by-slide script) | [PDF](docs/presentation/BioSense-AI_Presenter-Notes.pdf) |
| Leaflet, outside | [PNG](docs/leaflet/BioSense-AI_Leaflet_Outside.png) · [PDF](docs/leaflet/BioSense-AI_Leaflet_Outside.pdf) |
| Leaflet, inside | [PNG](docs/leaflet/BioSense-AI_Leaflet_Inside.png) · [PDF](docs/leaflet/BioSense-AI_Leaflet_Inside.pdf) |
| X-banner (2.5 × 6 ft) | [PDF](docs/banner/BioSense-AI_X-Banner_2.5x6ft.pdf) |
| ECG app README and verification report | [README](docs/ecg-cuffless-bp/ECG-App_README.pdf) · [Verification report](docs/ecg-cuffless-bp/ECG-App_Verification-Report.pdf) |

The leaflet and the banner were designed before the BIA development was finished, so they still mark BIA as "in development". The kiosk on the leaflet cover is a concept design.

<img src="docs/leaflet/BioSense-AI_Leaflet_Outside.png" alt="BioSense AI leaflet, outside">
<img src="docs/leaflet/BioSense-AI_Leaflet_Inside.png" alt="BioSense AI leaflet, inside">

## Repository structure

```
BioSense-AI/
├── README.md
├── assets/                    images used in this README
├── docs/
│   ├── report/                final project report (PDF)
│   ├── presentation/          slides (PDF + PowerPoint) and presenter notes
│   ├── leaflet/               tri-fold leaflet, outside and inside (PNG + PDF)
│   ├── banner/                2.5 × 6 ft X-banner
│   └── ecg-cuffless-bp/       ECG app README and verification report
├── media/
│   ├── photos/                hardware, ECG + cuffless BP and face analysis photos
│   ├── videos/                live recording and cuff comparison videos
│   ├── showcase-day/          ElectraXhibit 2.0 showcase photos and video
│   └── visitor-tests/         videos of two visitors trying the prototype
├── ecg-cuffless-bp/           ECG + cuffless BP module (current version)
│   ├── arduinocodes/          ESP32 firmware: V3 (current) and V2
│   └── BP_Project/            Python pipeline, live monitor, dashboard, calibration, dataset analysis
└── legacy/
    └── ECG_BP_Module/         first version of the module (superseded, kept for history)
```

## Run the ECG + cuffless BP module

Hardware: ESP32 DevKit, AD8232 ECG module with three gel electrodes, MAX30102 pulse oximeter module.

1. Upload [`ecg_ppg_bp_v3.ino`](ecg-cuffless-bp/arduinocodes/ecg_ppg_bp_v3/ecg_ppg_bp_v3.ino) with the Arduino IDE (board "ESP32 Dev Module", library "SparkFun MAX3010x Pulse and Proximity Sensor Library").
2. Install the Python packages and run the scripts (Windows; use your ESP32's COM port):

```
cd ecg-cuffless-bp/BP_Project
pip install -r requirements.txt
python hardware_check.py --port COM3      # 15 s self-test of the sensors
python live_monitor.py --port COM3        # live graphs, 30 s recording, then the dashboard
python AI_BP_Dashboard.py                 # re-open the newest recording
python bp_calibrate.py --sys 118 --dia 76 # optional: calibrate with your own cuff reading
```

Wiring, file guide and limitations: [`ecg-cuffless-bp/README.md`](ecg-cuffless-bp/README.md).

## Roadmap

- **Now:** integrated prototype.
- **Next:** improved measurement accuracy: per-person BP calibration, fitting the PAT slopes against a cuff during rest, exercise and recovery, a "PAT jump since calibration" check, and testing on more people.
- **Future:** advanced AI screening, cloud health records and a wider telemedicine network.

## Team

BioSense AI was developed by a student team at the Department of Electrical & Electronic Engineering, Ahsanullah University of Science and Technology (AUST).

| Part | By |
|---|---|
| ECG and cuffless blood pressure module | [@ashik5169](https://github.com/ashik5169) |
| Anthropometrics, temperature, BIA, computer vision, AI engine and kiosk integration | The BioSense AI team |

### Acknowledgements

- Our supervisor and the faculty of the Department of EEE, AUST, for their guidance.
- Everyone who tried BioSense AI at the showcase days.
- The UCI *Cuff-Less Blood Pressure Estimation* dataset: Kachuee, M., Kiani, M., Mohammadzade, H., & Shabany, M. (2015), UCI Machine Learning Repository, [doi:10.24432/C5B602](https://doi.org/10.24432/C5B602), CC BY 4.0.

## License

No open-source license has been chosen yet, so all rights are reserved by the authors. To ask about reuse, please open an issue. The UCI dataset used in the analysis is not included in this repository; see [`DATASET.md`](ecg-cuffless-bp/BP_Project/DATASET.md).
