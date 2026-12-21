"""Reusable numerical routines for the SignalSense demonstration."""
import numpy as np
from scipy import signal


def _real_samples(signal_input):
    samples = np.asarray(signal_input)
    # Accept boolean (binary), integer and floating-point real samples.
    if (samples.ndim != 1 or not samples.size
            or samples.dtype.kind not in "biuf" or not np.all(np.isfinite(samples))):
        raise ValueError("Expected a nonempty, finite, real one-dimensional signal.")
    return samples


def generate_signal(frequency, amplitude, duration, sample_rate):
    if not np.all(np.isfinite([frequency, amplitude, duration, sample_rate])):
        raise ValueError("Signal parameters must be finite.")
    if sample_rate <= 0 or duration <= 0 or not 0 < frequency < sample_rate / 2:
        raise ValueError("Signal frequency must be positive and below Nyquist.")
    t = np.arange(int(sample_rate * duration)) / sample_rate
    if t.size == 0:
        raise ValueError("Duration is too short for the sample rate.")
    return t, amplitude * np.sin(2 * np.pi * frequency * t)


def add_noise(signal_input, noise_level, rng=None):
    if not np.isfinite(noise_level) or noise_level < 0:
        raise ValueError("Noise level must be finite and nonnegative.")
    samples = _real_samples(signal_input)
    rng = np.random.default_rng() if rng is None else rng
    return samples + rng.normal(0, noise_level, samples.size)


def apply_lowpass_filter(signal_input, cutoff_freq, sample_rate, order=4):
    if not np.all(np.isfinite([cutoff_freq, sample_rate])) or not 0 < cutoff_freq < sample_rate / 2:
        raise ValueError("Cutoff frequency must be positive and below Nyquist.")
    samples = _real_samples(signal_input)
    if (isinstance(order, (bool, np.bool_)) or not isinstance(order, (int, np.integer))
            or order < 1):
        raise ValueError("Filter order must be a positive integer.")
    sos = signal.butter(order, cutoff_freq, fs=sample_rate, output="sos")
    return signal.sosfiltfilt(sos, samples)


def compute_fft(signal_input, sample_rate):
    x = _real_samples(signal_input)
    if not np.isfinite(sample_rate) or sample_rate <= 0:
        raise ValueError("FFT requires a finite, positive sample rate.")
    n = x.size
    # Convert integers before abs (the most negative signed integer otherwise
    # overflows), and scale before the transform so its internal sums cannot
    # overflow even when the final normalized spectrum is representable.
    x = x.astype(np.result_type(x.dtype, np.float64), copy=False)
    scale = np.max(np.abs(x))
    normalized = x / scale if scale != 0 else x
    magnitude = np.abs(np.fft.rfft(normalized)) / n
    magnitude[1:] *= 2
    if n % 2 == 0:
        magnitude[-1] /= 2
    with np.errstate(over="ignore", invalid="ignore"):
        magnitude *= scale
    if not np.all(np.isfinite(magnitude)):
        raise ValueError("FFT amplitude exceeds the representable numerical range.")
    return np.fft.rfftfreq(n) * sample_rate, magnitude
