# SupportIQ — AI-Powered Financial Complaint Intelligence

SupportIQ is an AI-powered financial complaint intelligence platform that analyzes consumer financial complaints, predicts their categories using Machine Learning, identifies urgency levels, and prioritizes complaints for human review.

The platform combines Natural Language Processing (NLP), Machine Learning, rule-based decision logic, and an interactive Streamlit dashboard to support more efficient complaint analysis.

## Key Features

- **AI Complaint Classification:** Automatically classifies financial complaints into five categories.
- **Confidence Analysis:** Displays prediction confidence and interprets confidence levels.
- **Urgency Detection:** Identifies complaint urgency using rule-based logic.
- **Smart Escalation:** Recommends escalation decisions based on complaint conditions.
- **Human Review Center:** Allows reviewers to manage complaint statuses.
- **Batch Processing:** Analyzes multiple complaints through CSV uploads.
- **Complaint History:** Stores and retrieves previously analyzed complaints.
- **Advanced Analytics:** Provides visual insights into complaint trends and classifications.
- **PDF Report Generation:** Generates complaint and analytics reports.

## Machine Learning

SupportIQ uses Natural Language Processing and TF-IDF feature extraction with a Logistic Regression classifier.

### Model Performance

| Metric | Score |
|---|---:|
| Accuracy | 85.58% |
| Macro F1-Score | 83.08% |
| Weighted F1-Score | 85.65% |

**Feature Extraction:** TF-IDF  
**Best Performing Model:** Logistic Regression  
**Vocabulary Size:** 10,000 features  
**N-gram Range:** Unigrams and Bigrams

These metrics are from the project's recorded test evaluation.

## Supported Complaint Categories

1. Debt Collection
2. Checking or Savings Account
3. Credit Card
4. Mortgage
5. Money Transfer / Virtual Currency

## Technology Stack

- **Programming Language:** Python
- **Machine Learning:** Scikit-learn
- **NLP:** TF-IDF
- **Data Processing:** Pandas, NumPy
- **Data Visualization:** Matplotlib
- **Web Application:** Streamlit
- **Database:** SQLite
- **PDF Generation:** ReportLab
- **Development Environment:** VS Code, Jupyter Notebook / Google Colab

## Project Structure

```text
SupportIQ/
│
├── app/
│   ├── app.py
│   ├── predict.py
│   ├── components/
│   ├── database/
│   │   └── db.py
│   ├── pages/
│   │   ├── 1_Overview.py
│   │   ├── 2_Complaint_Analysis.py
│   │   ├── 3_Batch_Processing.py
│   │   ├── 4_Complaint_History.py
│   │   ├── 5_Human_Review.py
│   │   ├── 6_Advanced_Analytics.py
│   │   └── 7_Report_Generation.py
│   └── utils/
│
├── data/
│   └── supportiq_cleaned_dataset.csv
│
├── models/
│   ├── logistic_regression.pkl
│   └── tfidf_vectorizer.pkl
│
├── outputs/
│
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Tanmayypandey/SupportIQ.git
```

### 2. Navigate to the Project Directory

```bash
cd SupportIQ
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

### 4. Activate the Environment

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 6. Run the Application

```bash
python -m streamlit run app/app.py
```

The application will open in your browser.

## Dataset

This project uses consumer financial complaint data from the Consumer Financial Protection Bureau (CFPB).

Dataset source: https://www.consumerfinance.gov/data-research/consumer-complaints/

The project uses cleaned complaint narratives for training and evaluation.

## Future Improvements

- Improve model confidence calibration.
- Explore transformer-based NLP models.
- Add authentication and role-based access.
- Deploy the application to a cloud platform.
- Improve monitoring and model evaluation.

## Author

**Tanmay Pandey**

B.Tech — Computer Science and Engineering (AI & ML)

GitHub: [Tanmayypandey](https://github.com/Tanmayypandey)


live demo: https://supportiq-nidfbcgabmbrain97jmxb6.streamlit.app/

---

*SupportIQ — Turning financial complaints into actionable intelligence.*
