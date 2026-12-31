@echo off
cd /d "C:\Users\Dell\OneDrive\Desktop\faq_chatbot"
call ".venv\Scripts\activate.bat"
streamlit run app.py --server.headless false
