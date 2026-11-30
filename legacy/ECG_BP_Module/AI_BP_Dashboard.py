import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from scipy.signal import butter, filtfilt, find_peaks


# ======================================
# LOAD DATA
# ======================================

data = pd.read_csv("live_data.csv")

time = data["Time"].values

ecg = data["ECG"].values

ir_signal = data["PPG_IR"].values
red_signal = data["PPG_RED"].values


fs = 1000


# ======================================
# FILTER FUNCTION
# ======================================

def bandpass(signal, low, high):

    nyq = fs / 2

    b, a = butter(
        3,
        [low / nyq, high / nyq],
        btype="band"
    )

    return filtfilt(b, a, signal)



# ======================================
# SIGNAL FILTERING
# ======================================

ecg_filtered = bandpass(
    ecg,
    5,
    25
)


ppg_filtered = bandpass(
    ir_signal,
    0.5,
    8
)



# ======================================
# ECG R PEAK DETECTION
# ======================================

r_peaks, _ = find_peaks(
    ecg_filtered,
    distance=int(0.45*fs),
    prominence=120
)



# ======================================
# PPG PEAK DETECTION
# ======================================

ppg_peaks, _ = find_peaks(
    ppg_filtered,
    distance=int(0.45*fs),
    prominence=150
)



# ======================================
# HEART RATE
# ======================================

if len(r_peaks) > 1:

    RR = np.diff(r_peaks)/fs

    HR = 60/np.mean(RR)

    avg_RR = np.mean(RR)*1000

else:

    HR = 0
    avg_RR = 0



# ======================================
# PAT CALCULATION
# ======================================

PAT = []


for r in r_peaks:

    next_ppg = ppg_peaks[ppg_peaks > r]


    if len(next_ppg) > 0:

        delay = (next_ppg[0]-r)/fs


        if 0.15 <= delay <= 0.6:

            PAT.append(delay)



if len(PAT) > 0:

    avg_PAT = np.mean(PAT)

else:

    avg_PAT = 0.3



# ======================================
# SpO2 CALCULATION FROM MAX30102
# RED + IR
# ======================================

ir_DC = np.mean(ir_signal)

red_DC = np.mean(red_signal)



ir_AC = np.std(
    ir_signal - ir_DC
)


red_AC = np.std(
    red_signal - red_DC
)



if (
    ir_DC != 0
    and red_DC != 0
    and ir_AC != 0
):

    R = (red_AC/red_DC)/(ir_AC/ir_DC)

    SpO2 = 110 - (25*R)


else:

    SpO2 = 98



SpO2 = np.clip(
    SpO2,
    90,
    100
)


SpO2 = round(
    SpO2,
    1
)



# ======================================
# BLOOD PRESSURE ESTIMATION
# ======================================

SYS = 120 - ((avg_PAT-0.3)*55)

DIA = 80 - ((avg_PAT-0.3)*30)



SYS = np.clip(
    SYS,
    90,
    160
)


DIA = np.clip(
    DIA,
    50,
    110
)
# ======================================
# STATUS CALCULATION
# ======================================

if 60 <= HR <= 100:

    hr_status = "Normal Range"

else:

    hr_status = "Outside Range"



if SpO2 >= 95:

    spo2_status = "Good Oxygen Level"

else:

    spo2_status = "Low Oxygen Level"



# Blood Pressure Classification

if SYS < 90 or DIA < 60:

    bp_status = "Low BP"


elif SYS >= 140 or DIA >= 90:

    bp_status = "High BP"


else:

    bp_status = "Normal BP"



# ======================================
# DASHBOARD
# ======================================


fig, axs = plt.subplots(
    2,
    1,
    figsize=(16,9),
    gridspec_kw={
        "height_ratios":[1,1]
    }
)



fig.suptitle(
    "AI-BASED ECG AND CUFFLESS BLOOD PRESSURE MONITORING SYSTEM",
    fontsize=22,
    fontweight="bold"
)



# ======================================
# ECG GRAPH
# ======================================


axs[0].plot(
    time,
    ecg_filtered,
    linewidth=1
)



axs[0].scatter(
    time[r_peaks],
    ecg_filtered[r_peaks],
    color="red",
    s=35
)



axs[0].set_title(
    "ECG Signal",
    fontsize=18
)



axs[0].set_ylabel(
    "ECG Amplitude (ADC Units)"
)



axs[0].set_xlabel(
    "Time (s)"
)



axs[0].grid(
    alpha=0.3
)



# ======================================
# PPG GRAPH
# ======================================


ppg_display = (
    ppg_filtered /
    np.max(abs(ppg_filtered))
)



axs[1].plot(
    time,
    ppg_display,
    linewidth=1
)



axs[1].scatter(
    time[ppg_peaks],
    ppg_display[ppg_peaks],
    color="red",
    s=35
)



axs[1].set_title(
    "PPG Signal",
    fontsize=18
)



axs[1].set_ylabel(
    "PPG Amplitude (Normalized Units)"
)



axs[1].set_xlabel(
    "Time (s)"
)



axs[1].grid(
    alpha=0.3
)



# ======================================
# COMPACT RESULT BOX
# ======================================


result_text = (

"MEASUREMENT RESULT\n\n"


f"Heart Rate\n"
f"{round(HR)} BPM\n"
f"Status: {hr_status}\n\n"



f"Average RR\n"
f"{round(avg_RR,1)} ms\n\n"



f"SpO2\n"
f"{SpO2} %\n"
f"Status: {spo2_status}\n\n"



f"PAT\n"
f"{round(avg_PAT,3)} sec\n\n"



"Blood Pressure\n"

f"{round(SYS)} / {round(DIA)} mmHg\n"

f"Status: {bp_status}"

)



fig.text(

    0.79,

    0.50,

    result_text,

    fontsize=12.5,

    va="center",


    bbox=dict(

        boxstyle="round,pad=0.5",

        facecolor="whitesmoke",

        edgecolor="black"

    )

)



# ======================================
# FINAL LAYOUT
# ======================================


plt.subplots_adjust(

    right=0.75,

    hspace=0.35

)



plt.show()