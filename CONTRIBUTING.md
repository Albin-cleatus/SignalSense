# Contributing

This project is a reference for educational numerical DSP and Streamlit visualization. Reproducible defect reports, focused fixes, independent reproduction and documentation improvements are welcome.

## Verification

Use Python 3.11 or 3.12, preferably in an isolated environment. From the repository root:

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m compileall -q app.py dsp.py signal_sense.py
```

Open a focused issue or pull request with the affected revision, expected and actual behavior, exact reproduction steps, tool/dependency versions and actual test results. Add a regression case for behavioral fixes. Do not commit credentials, private data or generated local build artifacts. Submit only material you have permission to contribute under the [MIT License](LICENSE).

Runs on synthetic signals and an offline zero-phase filter. Do not claim real-time hardware performance; the hosted instance is independent of local CI.

The primary maintainer is [Albin Cleatus](https://github.com/Albin-cleatus). Changes receive best-effort review; commercial support is not provided. See [maintenance scope](ROADMAP.md).
