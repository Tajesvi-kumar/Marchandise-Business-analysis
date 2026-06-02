# 📊 Merchandise Sales Analysis & Dashboard

A professional, high-performance **Streamlit-based Real-Time Sales & Merchandise Analytics Dashboard**. This application provides key financial insights, product analytics, customer demographics, and month-over-month performance trends using interactive visualizations powered by **Plotly**. It also simulates real-time transaction streaming.

---

## 🌟 Key Features

### 1. **Executive Overview Dashboard**
* **Dynamic KPIs**: Track Revenue, Net Profit, Sales Volume, Order Count, Shipping Charges, and Operating Expenses.
* **Month-to-Date (MTD) Progress**: Gauge indicators representing current month-to-date metrics relative to annual totals.
* **Interactive Line Trends**: Visualize performance over time for any metric.
* **Granular Transaction Viewer**: Click on any row in the **Recent Orders** table to instantly drill down into a comprehensive financial and customer breakdown (unit prices, age, buyer categories, location details, shipping type, and customer sentiments).

### 2. **Product Analysis Panel**
* **Category Breakdown**: Group sales and revenue by product categories (Clothing, Ornaments, etc.).
* **Shipping Optimization**: Track order distribution across Domestic vs. International shipping.
* **Customer Sentiment Mapping**: Connect star ratings and text-based reviews (Excellent, Good, Neutral, Poor, Terrible) directly with operational financials.
* **Drill-down Interactive Filter**: Selecting any bar or pie slice dynamically generates a deep-dive transaction-level details panel for that specific subset of products.

### 3. **Customer Demographics & Analytics**
* **Age Group & Gender Breakdown**: Segmented bar charts illustrating purchase patterns across various age tiers.
* **Buyer Categories**: Analyze sales velocity from One-time buyers to frequent/VIP customers.
* **Geographical Distribution**: Bar chart sorting orders by country to localize key revenue markets.
* **Rating vs. Sales Correlation**: Interactively explore how customer ratings influence overall purchase volume.

### 4. **Month-wise Financial Breakdown**
* **Growth Analytics (MoM)**: Auto-calculated Month-over-Month percentages for Orders, Quantity Sold, Expenses, Revenue, and Net Profits.
* **Daily Performance Trends**: Select any month to generate secondary line trends illustrating daily revenue and order fluctuations.
* **Micro-level Transaction Auditing**: Identify outliers by viewing exact daily transaction details under the trends.

### 5. **Live Real-Time Data Simulation**
* Toggling the **Live Real-Time Updates** checkbox starts a background simulation thread that appends new mock transactions dynamically every few seconds, updating the entire dashboard seamlessly.

---

## 🛠️ Technology Stack

* **Frontend Framework**: [Streamlit](https://streamlit.io/) (v1.28.0+)
* **Data Processing**: [Pandas](https://pandas.pydata.org/) (v2.0.0+), [NumPy](https://numpy.org/) (v1.24.0+)
* **Data Visualizations**: [Plotly Express & Graph Objects](https://plotly.com/python/) (v5.17.0+)
* **Programming Language**: Python (v3.9+)

---

## 🚀 Getting Started

### 📦 Prerequisites
Make sure you have Python 3.9 or higher installed on your machine.

### 📥 Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/Tajesvi-kumar/Marchandise-Business-analysis.git
   cd Marchandise-Business-analysis
   ```

2. **Set up a Virtual Environment** (Optional but highly recommended):
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

---

## 🖥️ Running the Application

To run the interactive Streamlit dashboard locally, execute:

```bash
streamlit run app.py
```

Once started, the dashboard will be accessible in your web browser at:
👉 **[http://localhost:8501](http://localhost:8501)**

---

## 📂 Project Structure

```directory
merchandise-sales-analysis/
│
├── .streamlit/
│   └── config.toml          # Streamlit UI & Server Configurations
│
├── app.py                   # Main Multi-page Dashboard Application
├── data_generator.py        # Core Engine for Historical & Real-Time Mock Data
├── requirements.txt         # Project Dependencies
├── .gitignore               # Excluded caches, virtual envs, and secrets
├── README.md                # Project Documentation
│
# Developer Utilities & Scratchfiles
├── check.py                 # Data generator validation script
├── test_app.py              # Streamlit simple validation test
└── test_df.py               # Session state state-management test
```

---

## 📝 License

This project is open-source and available under the [MIT License](LICENSE). Feel free to adapt and expand!
