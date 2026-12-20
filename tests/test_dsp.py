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

    def test_app_nyquist_controls(self):
        from pathlib import Path
        from streamlit.testing.v1 import AppTest

        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=15)
        app.run()
        self.assertEqual(len(app.exception), 0)
        app.slider(key="signal_frequency").set_value(50)
        app.slider(key="cutoff_frequency").set_value(100)
        app.run()
        next(s for s in app.slider if s.label == "Sample Rate (Hz)").set_value(100)
        app.run()
        self.assertEqual(len(app.exception), 0)
        for key in ("signal_frequency", "cutoff_frequency"):
            self.assertLess(app.slider(key=key).value, 50)
            self.assertEqual(app.slider(key=key).max, 49)
        app.button[0].click().run()
        self.assertEqual(len(app.exception), 0)
        self.assertEqual(len(app.error), 0)

    def test_fft_odd_length_amplitude(self):
        n = 101
        t = np.arange(n) / n
        f, a = compute_fft(np.sin(2 * np.pi * 12 * t), n)
        self.assertEqual(f[np.argmax(a)], 12)
        self.assertAlmostEqual(a[12], 1.0)

    def test_fft_rejects_nonfinite_or_complex_samples(self):
        for invalid in ([0, np.nan, 1], [0, np.inf, 1], [0, -np.inf, 1], [1 + 2j, 3 + 4j]):
            with self.subTest(samples=invalid), self.assertRaisesRegex(ValueError, "finite real samples"):
                compute_fft(invalid, 1000)

    def test_seeded_noise_is_reproducible(self):
        x = np.ones(20)
        a = add_noise(x, 0.5, np.random.default_rng(42))
        b = add_noise(x, 0.5, np.random.default_rng(42))
        np.testing.assert_array_equal(a, b)

    def test_invalid_parameters(self):
        for parameters in ((10, 1, float("inf"), 1000), (10, float("nan"), 1, 1000)):
            with self.assertRaises(ValueError):
                generate_signal(*parameters)
        with self.assertRaises(ValueError):
            add_noise(np.ones((2, 2)), 0.5)
        with self.assertRaises(ValueError):
            add_noise(np.ones(10), float("nan"))
        with self.assertRaises(ValueError):
            compute_fft(np.ones(10), float("nan"))

    def test_app_seeded_results(self):
        from pathlib import Path
        from streamlit.testing.v1 import AppTest

        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=15)
        app.run()
        app.button[0].click().run()
        self.assertEqual(len(app.exception), 0)
        self.assertEqual(len(app.error), 0)
        first = [metric.value for metric in app.metric]
        self.assertEqual(len(first), 2)
        self.assertLess(float(first[1]), float(first[0]))
        app.button[0].click().run()
        self.assertEqual(first, [metric.value for metric in app.metric])
