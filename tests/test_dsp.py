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

    def test_binary_signal_samples(self):
        # Boolean samples represent the usual numerical levels 0 and 1.
        binary = np.arange(100) % 2 == 0
        real = binary.astype(float)
        np.testing.assert_array_equal(add_noise(binary, 0), real)
        frequency, magnitude = compute_fft(binary, 100)
        expected_frequency, expected_magnitude = compute_fft(real, 100)
        np.testing.assert_array_equal(frequency, expected_frequency)
        np.testing.assert_array_equal(magnitude, expected_magnitude)
        np.testing.assert_allclose(apply_lowpass_filter(binary, 10, 100),
                                   apply_lowpass_filter(real, 10, 100))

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

    def test_fft_nyquist_amplitude(self):
        f, a = compute_fft(2.5 * (-1.0) ** np.arange(100), 100)
        self.assertEqual(f[-1], 50)
        self.assertAlmostEqual(a[-1], 2.5)
        np.testing.assert_allclose(a[:-1], 0, atol=1e-12)

    def test_fft_scaled_finite_amplitudes(self):
        for level in (1e-300, np.finfo(float).max / 2):
            with self.subTest(level=level), np.errstate(over="raise", invalid="raise"):
                _, dc = compute_fft(np.full(64, level), 64)
                self.assertEqual(dc[0], level)
                np.testing.assert_array_equal(dc[1:], 0)
                _, nyquist = compute_fft(level * (-1.) ** np.arange(64), 64)
                self.assertEqual(nyquist[-1], level)
                np.testing.assert_array_equal(nyquist[:-1], 0)
        integer_min = np.iinfo(np.int64).min
        _, magnitude = compute_fft(np.full(8, integer_min, dtype=np.int64), 8)
        self.assertEqual(magnitude[0], abs(float(integer_min)))

    def test_fft_rejects_unrepresentable_amplitude(self):
        # A square wave's fundamental can exceed its peak sample magnitude.
        square = np.tile([1., 1., -1., -1.], 4) * np.finfo(float).max
        with self.assertRaisesRegex(ValueError, "representable numerical range"):
            compute_fft(square, 16)

    def test_fft_frequency_grid_avoids_inverse_overflow(self):
        rate = 1e-320
        f, _ = compute_fft(np.ones(4), rate)
        np.testing.assert_array_equal(f, [0, rate / 4, rate / 2])

    def test_forward_backward_filter_gain_at_cutoff(self):
        _, x = generate_signal(20, 1, 10, 1000)
        y = apply_lowpass_filter(x, 20, 1000, 4)
        # Exclude edge transients to measure the steady-state magnitude gain.
        np.testing.assert_allclose(y[1000:-1000], 0.5 * x[1000:-1000], atol=1e-6)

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
        for invalid in (np.zeros((2, 100)), np.array([]), np.array([np.nan]),
                        np.array([np.inf]), np.array([1 + 2j])):
            for operation in (lambda x: add_noise(x, 0.1),
                              lambda x: compute_fft(x, 100),
                              lambda x: apply_lowpass_filter(x, 10, 100)):
                with self.subTest(invalid=invalid, operation=operation):
                    with self.assertRaises(ValueError):
                        operation(invalid)
        for order in (0, -1, 1.5, True):
            with self.subTest(order=order):
                with self.assertRaises(ValueError):
                    apply_lowpass_filter(np.ones(100), 10, 100, order)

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

    def test_app_preserves_generated_results(self):
        from pathlib import Path
        from streamlit.testing.v1 import AppTest

        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=15)
        app.run()
        next(c for c in app.checkbox if c.label == "Repeatable noise").set_value(False).run()
        app.button[0].click().run()
        first = [metric.value for metric in app.metric]
        self.assertEqual(len(first), 2)
        next(c for c in app.checkbox if c.label.startswith("Show full spectrum")).set_value(False).run()
        self.assertEqual(first, [metric.value for metric in app.metric])
        next(s for s in app.slider if s.label == "Sample Rate (Hz)").set_value(500).run()
        self.assertEqual(first, [metric.value for metric in app.metric])
        self.assertTrue(any("settings have changed" in item.value for item in app.info))
        app.button[0].click().run()
        self.assertEqual(len(app.exception), 0)
        self.assertEqual(len(app.info), 0)
