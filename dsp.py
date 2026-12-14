"""Reusable numerical routines for the SignalSense demonstration."""
import numpy as np
from scipy import signal


def generate_signal(frequency, amplitude, duration, sample_rate):
    if sample_rate <= 0 or duration <= 0 or not 0 < frequency < sample_rate / 2:
        raise ValueError("Signal frequency must be positive and below Nyquist.")
    t = np.arange(int(sample_rate * duration)) / sample_rate
    if t.size == 0:
        raise ValueError("Duration is too short for the sample rate.")
    return t, amplitude * np.sin(2 * np.pi * frequency * t)


def add_noise(signal_input, noise_level, rng=None):
    if noise_level < 0:
        raise ValueError("Noise level cannot be negative.")
    rng = np.random.default_rng() if rng is None else rng
    return np.asarray(signal_input) + rng.normal(0, noise_level, len(signal_input))


def apply_lowpass_filter(signal_input, cutoff_freq, sample_rate, order=4):
    if not 0 < cutoff_freq < sample_rate / 2:
        raise ValueError("Cutoff frequency must be positive and below Nyquist.")
    sos = signal.butter(order, cutoff_freq, fs=sample_rate, output="sos")
    return signal.sosfiltfilt(sos, signal_input)


def compute_fft(signal_input, sample_rate):
    x = np.asarray(signal_input)
    if x.ndim != 1 or x.size == 0 or sample_rate <= 0:
        raise ValueError("FFT requires a nonempty 1-D signal and positive sample rate.")
    n = x.size
    magnitude = np.abs(np.fft.rfft(x)) / n
    magnitude[1:] *= 2
    if n % 2 == 0:
        magnitude[-1] /= 2
    return np.fft.rfftfreq(n, 1 / sample_rate), magnitude
