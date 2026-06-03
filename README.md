# SentimentScope — NLP Sentiment Analysis Desktop Application

> **A professional-grade desktop application for classifying customer reviews and social media comments as Positive, Negative, or Neutral using multiple NLP techniques.**

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![NLP](https://img.shields.io/badge/NLP-Sentiment%20Analysis-blueviolet)
![GUI](https://img.shields.io/badge/GUI-CustomTkinter-00C7B7)
![License](https://img.shields.io/badge/License-MIT-green)

---

## 📌 Project Overview

**SentimentScope** is a desktop NLP tool that performs sentiment analysis using three different engines:

| Engine | Type | Best For |
|--------|------|----------|
| **VADER** | Rule-based (Lexicon) | Social media, informal text, emojis |
| **TextBlob** | Pattern-based | General-purpose text analysis |
| **DistilBERT** | Deep Learning (Transformer) | High-accuracy, complex/nuanced text |

### Key Features
- 🔬 **Single Text Analysis** — Analyze any text with one or all engines
- 📊 **Bulk CSV/Excel Import** — Process hundreds of reviews at once
- 📈 **Rich Visualizations** — Pie charts, bar charts, word clouds, histograms
- 💾 **Analysis History** — SQLite-backed with search and filtering
- 📥 **Export Results** — CSV and PDF report generation
- 🎨 **Premium Dark Theme** — Modern, professional Microsoft-inspired UI

---

## 🛠️ Technology Stack

| Component | Technology |
|-----------|-----------|
| **Language** | Python 3.10+ |
| **GUI Framework** | CustomTkinter |
| **NLP** | NLTK (VADER), TextBlob, Hugging Face Transformers |
| **Visualization** | Matplotlib, WordCloud |
| **Database** | SQLite |
| **Data Processing** | Pandas |
| **PDF Export** | FPDF2 |

---

## 🚀 Quick Start

### Option 1: One-Click Setup (Windows)
```
Double-click: setup_and_run.bat
```

### Option 2: Manual Setup
```bash
# 1. Create virtual environment
python -m venv venv

# 2. Activate it
venv\Scripts\activate       # Windows
source venv/bin/activate    # macOS/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the application
python main.py
```

---

## 📁 Project Structure

```
SentimentAnalyzer/
├── main.py                     # Entry point
├── requirements.txt            # Dependencies
├── setup_and_run.bat           # One-click launcher
├── README.md                   # This file
│
├── app/
│   ├── config.py               # Configuration & theme constants
│   ├── sentiment_app.py        # Main application class
│   │
│   ├── analyzers/              # NLP Engine Implementations
│   │   ├── base_analyzer.py    # Abstract base class
│   │   ├── vader_analyzer.py   # VADER sentiment analyzer
│   │   ├── textblob_analyzer.py # TextBlob analyzer
│   │   └── transformer_analyzer.py # DistilBERT transformer
│   │
│   ├── ui/                     # GUI Components
│   │   ├── sidebar.py          # Navigation sidebar
│   │   ├── single_analysis.py  # Single text analysis page
│   │   ├── bulk_analysis.py    # Bulk CSV/Excel analysis
│   │   ├── visualization.py    # Charts dashboard
│   │   ├── history_page.py     # Analysis history viewer
│   │   └── widgets.py          # Custom reusable widgets
│   │
│   ├── database/
│   │   └── db_manager.py       # SQLite operations
│   │
│   └── utils/
│       ├── text_preprocessor.py # Text cleaning pipeline
│       ├── chart_generator.py  # Matplotlib chart creation
│       └── export_manager.py   # CSV/PDF export
│
├── data/
│   └── sample_reviews.csv      # Demo dataset (50+ reviews)
│
└── exports/                    # Generated reports
```

---

## 📊 NLP Techniques Used

### 1. VADER (Valence Aware Dictionary and sEntiment Reasoner)
- **Type**: Rule-based lexicon approach
- **How it works**: Uses a pre-built dictionary of words with sentiment scores, handles negation, intensifiers, capitalization, emojis, and punctuation emphasis
- **Strengths**: Fast, no training required, excellent for social media

### 2. TextBlob
- **Type**: Pattern-based analysis
- **How it works**: Uses a trained Naive Bayes classifier on movie reviews corpus, provides polarity (-1 to +1) and subjectivity (0 to 1) scores
- **Strengths**: Simple API, includes subjectivity analysis

### 3. DistilBERT (Transformer)
- **Type**: Deep learning model
- **How it works**: Pre-trained on SST-2 dataset using transfer learning, fine-tuned DistilBERT architecture with attention mechanisms
- **Strengths**: State-of-the-art accuracy, understands context and nuance

---

## 🎓 Learning Outcomes

This project demonstrates proficiency in:

1. **Natural Language Processing** — Text preprocessing, tokenization, sentiment classification
2. **Machine Learning** — Pre-trained transformer models, transfer learning
3. **Software Architecture** — Clean separation of concerns, abstract base classes, modular design
4. **Desktop Application Development** — Event-driven GUI, threading for responsiveness
5. **Data Visualization** — Matplotlib integration, interactive charts
6. **Database Management** — SQLite CRUD operations, query optimization
7. **Object-Oriented Programming** — Inheritance, polymorphism, encapsulation

---

## 👤 Author

**Prajwal**
- Microsoft Internship Project
- Built with Python, NLTK, Transformers, CustomTkinter

---

## 📄 License

This project is licensed under the MIT License.
