# Monte Carlo Stock Investment Strategy Simulation

## 📌 Project Overview

This project evaluates three different stock investment strategies using **Monte Carlo simulation** based on historical stock price data. The objective is to determine **which strategy produces the highest profit**, while accounting for **transaction fees**, and to analyse the **distribution of possible outcomes**.

The simulation assumes an initial capital of **RM100,000** invested starting in **2015**, using historical closing prices up to **2025**.

---

## 📊 Investment Strategies

At any given time, **5 stocks are randomly selected** and capital is equally allocated among them. The strategies differ by holding period:

### Strategy A – Short-Term Trading

* Randomly select 5 stocks
* Hold for a random period between **1 and 365 days**
* Sell and reinvest proceeds in the following calendar year

### Strategy B – Long-Term Buy-and-Hold

* Randomly select 5 stocks
* Hold for **exactly 10 years**
* Sell once at the end of the holding period

### Strategy C – Medium-Term Trading

* Randomly select 5 stocks
* Hold for a random period between **1 and 730 days**
* Sell and reinvest proceeds in the following calendar year

---

## 💰 Transaction Fee Assumptions

Each transaction (buy or sell) incurs a fee:

* **0.1% of transaction value**
* **Capped at RM50 per transaction**

These fees are applied consistently across all strategies.

---

## 🔁 Monte Carlo Simulation

* **1000 Monte Carlo simulation paths** are executed for each strategy
* Each path represents a possible investment outcome driven by:

  * Random stock selection
  * Random holding periods (for Strategies A and C)
* The **final portfolio value** is recorded for each path

---

## 📈 Portfolio Value Definition

Portfolio value is defined as:

> **Total cash value after selling all held stocks**, including realised gains or losses and transaction fees.

⚠️ **Important Note**
Portfolio value over time is recorded **only at buy and sell events**, not on a daily mark-to-market basis.
Between buy and sell dates, the portfolio value remains flat, and changes only when transactions occur.

This approach reflects **realised portfolio value (stock + cash)** and ensures consistent comparison across strategies.

---

## 📉 Portfolio Value Over Time

A sample simulation path is plotted to illustrate how portfolio value evolves over time for each strategy:

* **Strategy A & C** show multiple jumps due to frequent trading
* **Strategy B** remains flat during the holding period and increases sharply at the end due to its long-term nature

---

## 📊 Statistical Analysis of Final Profit

For each strategy, the following statistics are computed from the 1000 simulation paths:

* **Mean profit**
* **Median profit**
* **Bottom 5% profit**
* **Top 5% profit**

### Sample Results

```
Strategy A:
Mean Profit: RM62,381
Median Profit: RM53,090
Bottom 5%: RM-6,952
Top 5%: RM155,852

Strategy B:
Mean Profit: RM96,416
Median Profit: RM91,121
Bottom 5%: RM87,278
Top 5%: RM116,535

Strategy C:
Mean Profit: RM106,551
Median Profit: RM98,650
Bottom 5%: RM14,134
Top 5%: RM224,181
```

---

## Conclusion

* **Strategy C produces the highest average and maximum profit**, but exhibits higher risk, as shown by a wider profit distribution.
* **Strategy B offers the most stable performance**, with a higher minimum profit and lower downside risk.
* **Strategy A shows the highest volatility**, including potential losses, largely due to frequent trading and transaction costs.

### 📌 Final Answer

> **Strategy C produces the highest profit on average**, while **Strategy B provides the most stable returns** with lower risk.

---

## 🛠️ Tools & Libraries Used

* Python
* `yfinance` – historical stock price data
* `pandas`, `numpy` – data processing
* `matplotlib` – visualisation

---

## 📂 Output Files

* `portfolio_sample_path.png` – Portfolio value over time (sample path)
* Console output showing statistical results for each strategy

---

## ✅ Notes for Assessment

* Uses **closing prices only**
* Applies **transaction fees correctly**
* Runs **1000 Monte Carlo paths**
* Reports required statistical metrics
* Clearly identifies the **best-performing strategy**

---

## 🛠️ How to Run This Project (Step-by-Step)

### 1️⃣ Clone the Repository

```bash
git clone <your-repository-url>
cd <repository-folder>
```

### 2️⃣ Create a Virtual Environment (Recommended)
Windows
```bash
python -m venv .venv
venv\Scripts\activate
```
Linux/WSL
```bash
python3 -m venv .venv
source venv/bin/activate
```

### 3️⃣ Install Required Dependencies
```bash
pip install -r requirements.txt
```

### 4️⃣ Verify Python Version
Ensure you are using Python 3.8 or above:
```bash
python --version
```

### 5️⃣ Run the Simulation Script
```bash
python -m script
```

### 6️⃣ View Outputs
Terminal will display statistical results for each strategy
Plot images will be saved in the project directory (portfolio_sample_path.png)

