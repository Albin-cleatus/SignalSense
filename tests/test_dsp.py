import unittest
import numpy as np
from dsp import generate_signal, add_noise, apply_lowpass_filter, compute_fft


class DSPTests(unittest.TestCase):
    def test_fft_amplitude_and_dc(self):
        t, x = generate_signal(10, 2, 1, 1000)
        f, a = compute_fft(x + 3, 1000)
        self.assertAlmostEqual(a[0], 3)
        self.assertAlmostEqual(a[np.argmin(abs(f-10))], 2)
        self.assertAlmostEqual(f[-1], 500)

    def test_filter(self):
        t = np.arange(1000) / 1000
        low = np.sin(2*np.pi*5*t)
        mixed = low + np.sin(2*np.pi*100*t)
        result = apply_lowpass_filter(mixed, 20, 1000, 8)
        self.assertLess(np.sqrt(np.mean((result[100:-100]-low[100:-100])**2)), 0.05)
        with self.assertRaises(ValueError):
            apply_lowpass_filter(mixed, 500, 1000)

    def test_zero_noise(self):
        np.testing.assert_array_equal(add_noise(np.ones(10), 0), np.ones(10))
