import matplotlib.pyplot as plt
import numpy as np
import streamlit as st

from dsp import generate_signal, add_noise, apply_lowpass_filter, compute_fft

st.set_page_config(layout="wide", page_title="SignalSense: Signal Simulation & Filtering")
st.title("SignalSense")
st.markdown("Generate a synthetic signal, add noise and compare the effects of low-pass filtering.")

st.sidebar.header("Signal Parameters")
sample_rate = st.sidebar.slider("Sample Rate (Hz)", 100, 5000, 1000, 100)
max_signal_freq = min(50, (sample_rate - 1) // 2)
if st.session_state.get("signal_frequency", 5) > max_signal_freq:
    st.session_state["signal_frequency"] = max_signal_freq
signal_freq = st.sidebar.slider("Signal Frequency (Hz)", 1, max_signal_freq, 5, key="signal_frequency")
signal_amp = st.sidebar.slider("Signal Amplitude", 0.1, 5.0, 1.0, 0.1)
duration = st.sidebar.slider("Duration (seconds)", 0.5, 5.0, 2.0, 0.5)

st.sidebar.header("Noise Parameters")
noise_level = st.sidebar.slider("Noise Level", 0.0, 2.0, 0.5, 0.1)
repeatable = st.sidebar.checkbox("Repeatable noise", value=True)
seed = st.sidebar.number_input("Random seed", min_value=0, max_value=2**32 - 1, value=42, disabled=not repeatable)

st.sidebar.header("Filter Parameters")
max_cutoff_freq = min(100, (sample_rate - 1) // 2)
if st.session_state.get("cutoff_frequency", 10) > max_cutoff_freq:
    st.session_state["cutoff_frequency"] = max_cutoff_freq
cutoff_freq = st.sidebar.slider("Filter Cutoff Frequency (Hz)", 1, max_cutoff_freq, 10, key="cutoff_frequency")
filter_order = st.sidebar.slider("Filter Order", 1, 10, 4)
show_full_spectrum = st.sidebar.checkbox("Show full spectrum (up to Nyquist)", value=True)

if st.sidebar.button("Generate & Process Signal"):
    try:
        time_vec, clean = generate_signal(signal_freq, signal_amp, duration, sample_rate)
        rng = np.random.default_rng(int(seed)) if repeatable else None
        noisy = add_noise(clean, noise_level, rng)
        filtered = apply_lowpass_filter(noisy, cutoff_freq, sample_rate, filter_order)

        noisy_error = np.sqrt(np.mean((noisy - clean) ** 2))
        filtered_error = np.sqrt(np.mean((filtered - clean) ** 2))
        columns = st.columns(2)
        columns[0].metric("Before filtering: RMS error", f"{noisy_error:.4f}")
        columns[1].metric("After filtering: RMS error", f"{filtered_error:.4f}")
        st.caption("RMS error is measured against the original clean signal, including any signal distortion caused by the filter.")

        series = (
            ("Clean", clean, "#2465ab"),
            ("Noisy", noisy, "#be453b"),
            ("Filtered", filtered, "#247b52"),
        )
        spectra = [compute_fft(samples, sample_rate) for _, samples, _ in series]
        spectrum_limit = sample_rate / 2
        if not show_full_spectrum:
            spectrum_limit = min(spectrum_limit, max(2 * signal_freq + 5, 2 * cutoff_freq))
        amplitude_limit = 1.1 * max(float(np.max(np.abs(samples))) for _, samples, _ in series)
        magnitude_limit = 1.1 * max(float(np.max(magnitude)) for _, magnitude in spectra)
        fig, axes = plt.subplots(3, 2, figsize=(14, 10), sharex="col", sharey="col")
        try:
            for row, ((label, samples, color), (frequency, magnitude)) in enumerate(zip(series, spectra)):
                axes[row, 0].plot(time_vec, samples, color=color)
                axes[row, 0].set(title=f"{label} signal", ylabel="Amplitude", xlim=(0, duration), ylim=(-amplitude_limit, amplitude_limit))
                axes[row, 1].plot(frequency, magnitude, color=color)
                axes[row, 1].axvline(cutoff_freq, color="gray", linestyle="--", label="Filter cutoff")
                axes[row, 1].set(title=f"{label} spectrum", ylabel="Magnitude", xlim=(0, spectrum_limit), ylim=(0, magnitude_limit))
                for axis in axes[row]:
                    axis.grid(True, alpha=0.25)
            axes[0, 1].legend(loc="upper right")
            axes[-1, 0].set_xlabel("Time (s)")
            axes[-1, 1].set_xlabel("Frequency (Hz)")
            fig.tight_layout()
            st.pyplot(fig)
        finally:
            plt.close(fig)
    except ValueError as error:
        st.error(str(error))
else:
    st.write("Adjust the parameters in the sidebar, then select **Generate & Process Signal**.")
