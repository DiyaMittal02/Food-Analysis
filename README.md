# 🍽️ Zomato Food Analytics — Bangalore Intelligence Platform

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.30+-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-ML-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-Interactive-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?style=for-the-badge&logo=sqlite&logoColor=white)

**A full-stack data science platform that transforms 40,000+ messy Zomato restaurant records into actionable business intelligence.**

[Features](#-features) • [Tech Stack](#%EF%B8%8F-tech-stack) • [Setup](#-setup) • [Screenshots](#-architecture)

</div>

---

## 🎯 About

This isn't just a dashboard — it's an **AI-powered Decision Support System** built on real Zomato Bangalore data. It combines data engineering, machine learning, and interactive visualization to deliver insights that a food business can actually act on.

From predicting ideal restaurant pricing with **Random Forest** to discovering hidden market competitors using **Cosine Similarity**, this project demonstrates production-grade data science skills.

---

## ✨ Features

### 📊 Dashboard — Market Overview
- **4 Real-Time KPIs**: Total restaurants, avg rating, median pricing, total engagement
- **Top 10 Food Hubs**: Horizontal bar chart showing restaurant density by area
- **Cuisine Popularity**: Interactive donut chart of top 8 cuisines
- **Rating Distribution**: Histogram showing quality spread across Bangalore
- **Price vs Quality**: Scatter plot revealing the cost-rating correlation

### 🔍 Restaurant Finder — Smart Discovery
- Filter by **budget**, **location**, and **sort** preference
- Results displayed as beautiful **Zomato-style restaurant cards**
- Color-coded **rating badges** (green/yellow/red — exactly like Zomato)

### 📈 Market Strategy — Business Intelligence
- **Market Gap Analysis**: Identifies locations where popular cuisines are missing or have low-quality competition
- **Sunburst Chart**: Visual hierarchy of opportunities by reason → location → cuisine
- **Value Quadrant**: Scatter plot with crosshairs showing where value gems and overpriced restaurants lie

### 🤖 AI Segments — Machine Learning Clustering
- **K-Means Clustering** (3 clusters) automatically segments all restaurants into:
  - 🟢 Budget Options
  - 🟡 Standard Choice
  - 🔴 Premium Experience
- Interactive scatter plot + segment profile table + distribution pie chart

### 🏆 Area Rankings — Quality Leaderboard
- **Bayesian Quality Scoring**: Combines rating (70%) with vote volume (log-scaled)
- Top 3 podium view + bubble chart + ranked list for 25 areas

### 🧬 Cuisine DNA — Deep Dive Analytics
- Volume vs Quality grouped bar chart for top 15 cuisines
- **Interactive Cuisine Explorer**: Select any cuisine → see stats, top restaurants, and price distribution

### 🔮 Price Predictor — ML-Powered
- **Random Forest Regressor** (100 trees, max_depth=12) trained on 40k+ data points
- Input cuisine + location + expected rating + votes → get **predicted ideal price**
- Shows **feature importance** chart and **market context** (area average comparison)

### 🍽️ Similar Restaurant Finder — Recommendation Engine
- **Cosine Similarity** on standardized feature vectors (cuisine, location, rating, votes, cost)
- Type any restaurant name → get 8 most similar restaurants with **match percentage**

### ⚔️ Competitor Spy — Competitive Intelligence
- Enter any restaurant → automatically find **all direct competitors** (same area + cuisine)
- Comparison scatter plot with the target restaurant highlighted as a ⭐ star
- **Auto-generated insights**: Rating advantage/gap, price positioning analysis

### 🎰 Surprise Me — Random Discovery
- Set minimum rating + budget → click "Surprise Me!" for a random pick with confetti 🎊
- **Quick Search**: Instant lookup across 40k+ restaurants

---

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Data Store** | SQLite | High-performance relational queries |
| **Processing** | Pandas, NumPy | Data cleaning, transformation, vectorization |
| **Machine Learning** | Scikit-learn | K-Means clustering, Random Forest regression |
| **Similarity Engine** | Cosine Similarity | Content-based restaurant recommendations |
| **Visualization** | Plotly | Interactive, themed charts |
| **Frontend** | Streamlit | Responsive dashboard UI |
| **Styling** | Custom CSS | Zomato-inspired design system |

---

## 🚀 Setup

### Prerequisites
- Python 3.10+
- pip

### Installation

```bash
# Clone the repository
git clone https://github.com/DiyaMittal02/Food-Analysis.git
cd Food-Analysis

# Install dependencies
pip install -r requirements.txt

# Initialize the database (first time only)
python scripts/database_manager.py

# Run the application
streamlit run app.py
```

> **Note**: The raw `zomato.csv` dataset (574MB) is not included in the repo. The pre-built SQLite database (`data/food_analysis.db`) is included and ready to use.

---

## 🏗️ Architecture

```
Food-Analysis/
├── app.py                    # Main Streamlit application (11 pages)
├── requirements.txt          # Python dependencies
├── .streamlit/
│   └── config.toml           # Zomato theme configuration
├── scripts/
│   ├── database_manager.py   # SQLite setup & query engine
│   ├── recommender.py        # ML models (clustering, prediction, similarity)
│   └── data_generator.py     # Synthetic data generator
├── data/
│   └── food_analysis.db      # Pre-built SQLite database (40k+ records)
└── README.md
```

---

## 💡 Key Technical Highlights

- **Cuisine Normalization**: Exploded multi-valued cuisine columns into a clean relational model
- **Market Gap Analysis**: Cross-referencing top cuisines × locations to find underserved areas
- **Bayesian Quality Scoring**: Area ranking that fairly balances rating with vote volume
- **K-Means Market Segmentation**: Unsupervised ML to discover natural business tiers
- **Price Prediction**: Random Forest trained on real data for pricing intelligence
- **Cosine Similarity Recommendations**: Content-based filtering for restaurant discovery
- **Competitive Intelligence**: Automated rival analysis with actionable insights
- **Streamlit Caching**: `@st.cache_data` and `@st.cache_resource` for sub-second reloads

---

## 📄 License

This project is open-source and available under the [MIT License](LICENSE).

---

<div align="center">

**Built with ❤️ by [Diya Mittal](https://github.com/DiyaMittal02)**

</div>
