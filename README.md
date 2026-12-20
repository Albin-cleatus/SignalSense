# SignalSense

[![MIT License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE) [![Python checks](https://github.com/Albin-cleatus/SignalSense/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Albin-cleatus/SignalSense/actions/workflows/ci.yml)

Interactive digital signal processing (DSP) demonstration built with Python, SciPy and Streamlit. Python 3.11 and 3.12 are tested in CI.

[Live demo](https://signalsense.streamlit.app)

## What it demonstrates

- Sine-wave generation with configurable amplitude, frequency, duration and sample rate.
- Additive white Gaussian noise simulation with an optional repeatable random seed.
- Butterworth low-pass filtering with configurable cutoff and order.
- Time-domain comparison and FFT magnitude spectra of clean, noisy and filtered signals on shared axes.
- Numerical RMS error before and after filtering, measured against the clean input.

## Signal processing pipeline

`Signal generation → Noise injection → Butterworth low-pass filter → Time-domain and FFT visualization`

The application uses `scipy.signal.butter` and `scipy.signal.sosfiltfilt` (second-order sections) for offline zero-phase filtering, and `numpy.fft.rfft` for frequency analysis. This is a software demonstration, not a real-time embedded or RTL implementation.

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

## Example demonstration

Set the signal frequency to 5 Hz, amplitude to 1, duration to 2 seconds, sample rate to 1000 Hz, noise level to 0.5, filter cutoff to 10 Hz and filter order to 4. Select **Generate & Process Signal**. The clean spectrum should show a peak at 5 Hz; filtering should reduce much of the higher-frequency noise while retaining the low-frequency tone. By default, **Repeatable noise** is enabled with random seed 42. Generating again with the same settings reproduces the noise in the same numerical environment. Disable the option to generate a fresh realization. The RMS error measurements include both residual noise and distortion of the clean signal. The full Nyquist-range spectrum is shown by default; turn it off to focus on the tone and filter cutoff.

Both the signal frequency and filter cutoff must be strictly below half the sample rate. At 100 Hz sampling, the interface limits both integer frequency controls to 49 Hz or lower; increase the sample rate to use a higher frequency. The generated measurements and signal plots persist when the spectrum view is changed. The view continues to display the last processed signal until the generation button is selected again.

The filter is applied offline in both directions, so it is not a causal real-time filter. Away from edge transients, its effective magnitude response is the square of the single-pass Butterworth response. At the stated cutoff the amplitude is approximately half the input (−6.02 dB). The FFT uses the complete record with a rectangular window. Frequency resolution is `sample_rate / number_of_samples`; tones between bins can exhibit spectral leakage.

## Repository contents

- `app.py` — Streamlit interface.
- `dsp.py` — reusable DSP functions.
- `signal_sense.py` — legacy application entry point.
- `tests/test_dsp.py` — numerical regression tests.
- `requirements.txt` — Python dependencies.

## Limitations

The demonstration uses synthetic signals. The filter cutoff must be below the Nyquist frequency. No hardware implementation or measured hardware performance is claimed.

## Author

Albin Cleatus

## Verification

```bash
python -m unittest discover -s tests -v
```

The single-sided spectrum includes DC and the Nyquist bin (for even-length inputs), with correct amplitude scaling. The low-pass filter uses numerically stable second-order sections. Tests check the steady-state half-amplitude gain at cutoff, the even-length Nyquist bin, odd-length FFT amplitude, finite real-valued input validation, reproducible noise, and Streamlit interactions. The hosted demo is independent of local test results.

## Maintenance and licensing

[Contributing](CONTRIBUTING.md) · [Roadmap](ROADMAP.md) · [Security reporting](SECURITY.md) · [MIT license](LICENSE) · [Provenance](NOTICE.md)

Original repository material is licensed under MIT; external dependencies retain their respective terms. The primary maintainer is Albin Cleatus. Report actual defects with reproducible evidence.
