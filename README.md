# AI FAQ Support Chatbot

## Project Overview
AI FAQ Support Chatbot is a Python-based application designed to answer frequently asked questions using Natural Language Processing (NLP) techniques.

It uses a hybrid approach combining TF-IDF and Fuzzy Matching to identify relevant answers from the FAQ dataset.

## Features
- Intelligent FAQ-based Question Answering
- NLP Text Preprocessing
- Hybrid TF-IDF and Fuzzy Matching
- Category Filtering
- Adjustable Confidence Threshold
- Voice Input Support
- User Feedback System
- Feedback Analytics
- Unanswered Query Tracking
- Automated Testing

## Technologies Used
- Python
- Streamlit
- NLTK
- Scikit-learn
- SpeechRecognition
- Pytest

## Project Structure

```text
faq_chatbot/
│
├── app.py
├── evaluate.py
├── requirements.txt
├── run_chatbot.bat
├── run_chatbot.vbs
│
├── src/
│   ├── chatbot.py
│   └── preprocess.py
│
├── data/
│   └── faqs.json
│
├── tests/
│   ├── test_chatbot.py
│   └── test_dataset.py
│
└── README.md
```

## Installation

1. Clone the repository:

```bash
git clone YOUR_REPOSITORY_URL
```

2. Open the project folder:

```bash
cd faq_chatbot
```

3. Create a virtual environment:

```bash
python -m venv .venv
```

4. Activate the environment:

```bash
.venv\Scripts\activate
```

5. Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the Application

```bash
streamlit run app.py
```

The application will open in your web browser.

## Run Tests

```bash
python -m pytest -v
```

## Project Purpose

This project was developed to demonstrate the practical application of Python, Natural Language Processing, Machine Learning and chatbot development.

## Author

Developed as part of an Internship Project.