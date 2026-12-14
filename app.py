import matplotlib.pyplot as plt
import streamlit as st

from dsp import generate_signal, add_noise, apply_lowpass_filter, compute_fft

# --- Streamlit App ---
st.set_page_config(layout="wide", page_title="SignalSense: Signal Simulation & Filtering")
st.title(" SignalSense: Signal Simulation & Filtering")
st.markdown("Simulate, add noise, filter, and visualize synthetic signals interactively.")

# Footer credit

# --- Sidebar Controls ---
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

st.sidebar.header("Filter Parameters")
max_cutoff_freq = min(100, (sample_rate - 1) // 2)
if st.session_state.get("cutoff_frequency", 10) > max_cutoff_freq:
    st.session_state["cutoff_frequency"] = max_cutoff_freq
cutoff_freq = st.sidebar.slider("Filter Cutoff Frequency (Hz)", 1, max_cutoff_freq, 10, key="cutoff_frequency")
filter_order = st.sidebar.slider("Filter Order", 1, 10, 4)

# --- Generate & Visualise ---
if st.sidebar.button("Generate & Process Signal"):
    try:
        st.info("Generating and processing signal...")

        time_vec, clean = generate_signal(signal_freq, signal_amp, duration, sample_rate)
        noisy = add_noise(clean, noise_level)
        filtered = apply_lowpass_filter(noisy, cutoff_freq, sample_rate, filter_order)

        xf_clean, yf_clean = compute_fft(clean, sample_rate)
        xf_noisy, yf_noisy = compute_fft(noisy, sample_rate)
        xf_filtered, yf_filtered = compute_fft(filtered, sample_rate)

        fig, axs = plt.subplots(3, 2, figsize=(16, 12))

        axs[0, 0].plot(time_vec, clean, label='Clean', color='blue')
        axs[0, 0].set(title='Clean Signal (Time Domain)', xlabel='Time [s]', ylabel='Amplitude', xlim=(0, duration))
        axs[0, 0].legend(); axs[0, 0].grid(True)

        axs[0, 1].plot(xf_clean, yf_clean, color='blue')
        axs[0, 1].set(title='Clean Signal (FFT)', xlabel='Frequency [Hz]', ylabel='Magnitude', xlim=(0, min(sample_rate / 2, 2 * signal_freq + 5)), ylim=(0, signal_amp * 1.2))
        axs[0, 1].grid(True)

        axs[1, 0].plot(time_vec, noisy, label='Noisy', color='red', alpha=0.7)
        axs[1, 0].set(title='Noisy Signal (Time Domain)', xlabel='Time [s]', ylabel='Amplitude', xlim=(0, duration))
        axs[1, 0].legend(); axs[1, 0].grid(True)

        axs[1, 1].plot(xf_noisy, yf_noisy, color='red', alpha=0.7)
        axs[1, 1].set(title='Noisy Signal (FFT)', xlabel='Frequency [Hz]', ylabel='Magnitude', xlim=(0, min(sample_rate / 2, 2 * signal_freq + 5)))
        axs[1, 1].grid(True)

        axs[2, 0].plot(time_vec, filtered, label='Filtered', color='green')
        axs[2, 0].set(title='Filtered Signal (Time Domain)', xlabel='Time [s]', ylabel='Amplitude', xlim=(0, duration))
        axs[2, 0].legend(); axs[2, 0].grid(True)

        axs[2, 1].plot(xf_filtered, yf_filtered, color='green')
        axs[2, 1].set(title='Filtered Signal (FFT)', xlabel='Frequency [Hz]', ylabel='Magnitude', xlim=(0, min(sample_rate / 2, 2 * signal_freq + 5)), ylim=(0, signal_amp * 1.2))
        axs[2, 1].grid(True)

        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    except ValueError as ve:
        st.error(f"❌ Error: {ve}")
else:
    st.write("Use the sidebar to adjust parameters, then click the button to generate and filter your signal.")

# Written by Albin Cleatus
