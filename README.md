# 📊 Superstore Executive BI Dashboard

**BIDM - Assignment 3: Build & Deploy Your Executive BI Dashboard**

An interactive executive dashboard built with **Streamlit** and **Plotly** that analyzes
4 years (2015-2018) of US retail sales from the Superstore dataset: 9,994 order lines,
$2.30M in sales and $286K in profit.

## 🔴 Live Demo

> **[Live app URL goes here after deploying to Streamlit Community Cloud]**

## 📸 Screenshots

> Add 2-3 screenshots of the running app here (KPI cards, charts, sidebar filters).

## ✨ Features

- **4 sidebar filters** - order date range, region, category, customer segment -
  with empty-state handling (shows a friendly warning instead of crashing)
- **5 KPI cards** - total sales, total profit, profit margin, orders, average discount -
  with deltas vs. the previous equal-length period
- **Automated insight callout** - computed live from the current filter selection
- **4 interactive Plotly visuals**:
  1. Monthly sales trend (line)
  2. Sales vs profit by category (grouped bar)
  3. Discount vs profit by sub-category (bubble scatter)
  4. Region → State sales drilldown (treemap)
- **CSV download** of the filtered data + data preview

## 🗂️ Project structure

```
├── app.py                  # the Streamlit app
├── data/
│   └── superstore.csv      # the dataset (loaded with a relative path)
├── .streamlit/
│   └── config.toml         # custom theme
├── requirements.txt
├── .gitignore
└── README.md
```

## 🚀 Run it locally

```bash
python -m venv .venv
source .venv/bin/activate        # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## ☁️ Deployment (Streamlit Community Cloud)

1. Push this repo to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
3. Click **New app**, pick this repo, branch `main`, file `app.py` → **Deploy**.
4. Paste the live URL in the **Live Demo** section above.

## 📊 Dataset

- **Source:** Sample Superstore dataset (Kaggle / Tableau Public sample data)
- **Size:** 9,994 rows, 21 columns
- **Coverage:** US retail orders, Jan 2015 - Dec 2018

## 💡 Business recommendations

1. **Fix the Tables sub-category.** Tables lost **$17.7K** over 4 years - the only
   big loss-maker, driven by heavy discounting. Cap discounts on Furniture and
   reprice or delist the worst SKUs.
2. **Invest in Technology and the West region.** Technology is the most profitable
   category (**$145K** profit on $836K sales, a 17% margin) and the West leads all
   regions (**$725K** sales). Prioritize marketing budget and stock there.
3. **Review Furniture pricing.** Furniture sells almost as much as Technology
   ($742K) but returns only **$18K** profit (2.5% margin vs. 12.5% overall).
   Even a small price or discount correction moves total profit significantly.
