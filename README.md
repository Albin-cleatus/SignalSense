# SignalSense

Interactive digital signal processing (DSP) demonstration built with Python, SciPy and Streamlit.

[Live demo](https://signalsense.streamlit.app)

## What it demonstrates

- Sine-wave generation with configurable amplitude, frequency, duration and sample rate.
- Additive white Gaussian noise simulation.
- Butterworth low-pass filtering with configurable cutoff and order.
- Time-domain comparison and FFT magnitude spectra of clean, noisy and filtered signals.

## Signal processing pipeline

`Signal generation → Noise injection → Butterworth low-pass filter → Time-domain and FFT visualization`

The application uses `scipy.signal.butter` and `scipy.signal.filtfilt` for offline zero-phase filtering, and `numpy.fft` for frequency analysis. This is a software demonstration, not a real-time embedded or RTL implementation.

## Run locally

```bash
git clone https://github.com/Albin-cleatus/SignalSense.git
cd SignalSense
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run app.py
```

On Windows PowerShell, activate the environment with `.venv\Scripts\Activate.ps1` instead.

## Repository contents

- `app.py` — signal generation, filtering, FFT computation and Streamlit interface.
- `requirements.txt` — Python dependencies.

## Limitations

The demonstration uses synthetic signals. The filter cutoff must be below the Nyquist frequency. No hardware implementation or measured hardware performance is claimed.

## Author

Albin Cleatus
