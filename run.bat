@echo off
cd /d P:\AI_Innovation_project\Workflow_engine
echo Starting FeatureFlow AI...
streamlit run app.py --server.port 8501 --server.headless false
