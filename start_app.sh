#!/bin/bash
cd /home/jwcpb1/traction_project
export STREAMLIT_EMAIL=""
/home/jwcpb1/.venv/bin/python -m streamlit run eos_coach.py --server.port 8501 --server.headless true