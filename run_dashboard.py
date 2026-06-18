#!/usr/bin/env python3
"""Run the Streamlit dashboard with a single command."""
import os
import sys
import subprocess

ROOT = os.path.dirname(__file__)
APP = os.path.join(ROOT, "streamlit_app.py")

def main():
    if not os.path.exists(APP):
        print("streamlit_app.py not found in project root.")
        sys.exit(1)

    try:
        import streamlit  # noqa: F401
    except Exception:
        print("Streamlit is not installed in the current environment.")
        print("Install with: pip install streamlit")
        sys.exit(1)

    cmd = [sys.executable, "-m", "streamlit", "run", APP] + sys.argv[1:]
    print("Running:", " ".join(cmd))
    return subprocess.call(cmd)

if __name__ == "__main__":
    sys.exit(main())
