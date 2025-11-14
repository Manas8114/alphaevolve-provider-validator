@echo off
echo Starting Healthcare Provider Validation Backend...
cd backend
pip install -r requirements.txt
python start_backend.py
