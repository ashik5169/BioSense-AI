# ECG_BP_Module (first version, superseded)

> [!WARNING]
> Kept for history only. Do not use this version. The current module is in [`../../ecg-cuffless-bp`](../../ecg-cuffless-bp).

This is the first packaged version of the ECG + cuffless BP module, prepared on 27 Sep 2026 so that it could be integrated on the Raspberry Pi. It reads a recorded CSV file and shows an ECG + PPG dashboard with heart rate, RR interval, SpO₂, PAT and a BP estimate.

A later end-to-end review found that its numbers were not real measurements:

- It assumes a 1000 Hz sampling rate, while the firmware of that time really streamed about 25 samples per second, so every filter, peak distance and time value is wrong.
- When no PAT is found it falls back to PAT = 0.3 s, which always gives a BP close to 120/80.
- It clips SpO₂ to 90–100 %, which hides invalid values.
- It picks maxima of the raw infrared signal, which are the troughs of the pulse.

All of these are fixed in the current version: a fixed 250 Hz firmware clock, the sampling rate measured from the timestamps, no default values, and quality checks that label unreliable readings.

The recording this version was distributed with (`live_data.csv`) is a raw personal ECG/PPG recording and is not published, so this folder does not run on its own.
