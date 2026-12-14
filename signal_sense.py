"""Legacy Streamlit entry point; execute the maintained application on every rerun."""
import runpy

runpy.run_module("app", run_name="__main__")
