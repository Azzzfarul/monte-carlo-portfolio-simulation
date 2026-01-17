import yfinance as yf
import pandas as pd
import numpy as np
import random
import matplotlib.pyplot as plt

# --- CONFIGURATION ---
#[span_9](start_span)
ALL_TICKERS = ["7113.KL", "1155.KL", "1295.KL", "1023.KL", "5183.KL", "5225.KL"] # Add your full list here[span_9](end_span)

# --- CACHE HISTORICAL CLOSING PRICES 💾
price_data = {}
valid_tickers = []

for ticker in ALL_TICKERS:
    try:
        df = yf.download(ticker, start="2015-01-01", end="2026-01-01", progress=False)
        if df is None or df.empty:
            print(f"Skipping {ticker}: no data 💾")
            continue
        df.index = pd.to_datetime(df.index)
        price_data[ticker] = df['Close']
        valid_tickers.append(ticker)
    except Exception as e:
        print(f"Skipping {ticker}: {e} 💾")

#[span_10](start_span)
INITIAL_CAPITAL = 100000 #[span_10](end_span)
#[span_11](start_span)
START_YEAR = 2015 #[span_11](end_span)
#[span_12](start_span)
FEE_RATE = 0.001 # 0.1%[span_12](end_span)
#[span_13](start_span)
FEE_CAP = 50.0   # RM50[span_13](end_span)

# --- HELPER FUNCTIONS ---

def calculate_fee(amount):
    """Calculates fee: 0.1% capped at RM50."""
    fee = amount * FEE_RATE
    return min(fee, FEE_CAP)

def get_first_price_in_year(ticker, year):  # 💾 new helper
    """Return first available price in a given year for ticker."""
    if ticker not in price_data:
        return None, None
    series = price_data[ticker]
    year_series = series[series.index.year == year]
    if year_series.empty:
        return None, None
    first_date = year_series.index[0]
    price = year_series.iloc[0]
    return first_date, price

def get_price_on_or_before(ticker, date_obj):
    """
    Return closing price on or before date_obj using cached data 💾
    """
    if ticker not in price_data:
        return None

    series = price_data[ticker]
    filtered = series[series.index <= date_obj]
    if filtered.empty:
        return None
    price = filtered.iloc[-1]  # scalar
    if isinstance(price, pd.Series):
        price = price.item()  # make sure it's a float
    return price

def run_simulation(strategy_type, return_history=False):
    current_cash = INITIAL_CAPITAL
    current_year = START_YEAR
    portfolio_value_history = []

    final_year = 2025
    current_date = pd.Timestamp(f"{current_year}-01-01")
    
    while current_date.year < final_year:
        # 1. Select 5 stocks randomly
        selected_tickers = random.sample(valid_tickers, k=5)
        allocation_per_stock = current_cash / 5
        holdings = []

        # 2. Buy Stocks
        total_invested = 0
        fees_paid = 0

        actual_buy_dates = []  # 💾 keep track of actual buy dates per ticker

        for ticker in selected_tickers:
            price = get_price_on_or_before(ticker, current_date)
            buy_date = current_date
            if price is None or np.isnan(price):
                # 💾 find first available price in that year
                buy_date, price = get_first_price_in_year(ticker, current_date.year)
                if price is None:  # 💾 still no data, skip this ticker
                    continue
            actual_buy_dates.append(buy_date)  # 💾 record actual buy date

            fee = calculate_fee(allocation_per_stock)
            net_alloc = allocation_per_stock - fee
            units = net_alloc / price

            holdings.append({'ticker': ticker, 'units': units, 'buy_price': price})
            total_invested += allocation_per_stock
            fees_paid += fee

        if not holdings:  # 💾 if none of the selected tickers had data, skip this iteration
            current_date += pd.DateOffset(years=1)
            continue

        # Use the **latest buy date** among the tickers for selling calculation 💾
        buy_date_max = max(actual_buy_dates)

        current_cash -= total_invested

        # 3. Determine Sell Date
        if strategy_type == 'B':
            sell_date = buy_date_max + pd.DateOffset(years=10)  # 💾 hold 10 years from latest buy
        elif strategy_type == 'A':
            days_to_hold = random.randint(1, 365)
            sell_date = buy_date_max + pd.Timedelta(days=days_to_hold)
        elif strategy_type == 'C':
            days_to_hold = random.randint(1, 730)
            sell_date = buy_date_max + pd.Timedelta(days=days_to_hold)

        if sell_date > pd.Timestamp(f"{final_year}-12-31"):
            sell_date = pd.Timestamp(f"{final_year}-12-31")


        # 4. Sell Stocks
        total_proceeds = 0
        for item in holdings:
            price = get_price_on_or_before(item['ticker'], sell_date)
            if price is None:
                price = price_data[item['ticker']].iloc[-1]  # 💾 fallback last available
                # print("the last price used is", price)  # optional debug

            if isinstance(price, pd.Series):
                price = float(price.iloc[0])
            else:
                price = float(price)

            try:
                units = float(item['units'].iloc[0])
            except AttributeError:
                units = float(item['units'])
            gross_value = units * price
            fee = calculate_fee(gross_value)
            net_proceeds = gross_value - fee
            total_proceeds += net_proceeds

        current_cash += total_proceeds

        if return_history:
            if strategy_type == 'B':
                # 💾 generate flat points each year from buy to sell
                year = buy_date_max.year
                while pd.Timestamp(f"{year}-12-31") < sell_date:
                    portfolio_value_history.append((pd.Timestamp(f"{year}-12-31"), INITIAL_CAPITAL))  # 💾 flat value each year
                    year += 1
                # 💾 finally append the sell date with updated cash
                print("Appending sell date:", sell_date, "with cash:", current_cash)
                portfolio_value_history.append((sell_date, current_cash))
            else:
                # A and C: keep the current append logic
                portfolio_value_history.append((current_date, INITIAL_CAPITAL if current_date.year==START_YEAR else current_cash))
                portfolio_value_history.append((sell_date, current_cash))

        # 5. Loop Logic
        if strategy_type == 'B':
            break

        next_year = sell_date.year + 1
        current_date = pd.Timestamp(f"{next_year}-01-01")
        if current_date.year >= final_year:
            break

    return current_cash, portfolio_value_history

# --- MAIN EXECUTION ---
if __name__ == "__main__":
    
    results = {'A': [], 'B': [], 'C': []}
    
    print("Running Monte Carlo Simulations (This may take time)...")
    
    # 1. [span_23](start_span)Run 1000 Monte Carlo paths[span_23](end_span)
    # Note: For speed in this example, I loop 10 times. Change range to 1000.
    SIMULATIONS = 1000 

    # print(get_price_on_or_before("7113.KL", pd.Timestamp("2015-01-01")))
    # print(get_price_on_or_before("5225.KL", pd.Timestamp("2015-01-01")))
    # print(get_price_on_or_before("1155.KL", pd.Timestamp("2015-01-01")))
    # print(get_price_on_or_before("1295.KL", pd.Timestamp("2015-01-01")))
    # print(get_price_on_or_before("1023.KL", pd.Timestamp("2015-01-01")))
    # print(get_price_on_or_before("5183.KL", pd.Timestamp("2015-01-01")))
    
    for i in range(SIMULATIONS):
        if i % 10 == 0: print(f"Simulating path {i}...")
        results['A'].append(run_simulation('A')[0])
        results['B'].append(run_simulation('B')[0])
        results['C'].append(run_simulation('C')[0])

    # 2. [span_24](start_span)Calculate Statistics[span_24](end_span)
    for strat in ['A', 'B', 'C']:
        profits = np.array(results[strat]) - INITIAL_CAPITAL
        mean_profit = np.mean(profits)
        median_profit = np.median(profits)
        bottom_5 = np.percentile(profits, 5)
        top_5 = np.percentile(profits, 95)
        
        print(f"\nStrategy {strat} Statistics:")
        print(f"Mean Profit: RM{mean_profit:,.2f}")
        print(f"Median Profit: RM{median_profit:,.2f}")
        print(f"Bottom 5%: RM{bottom_5:,.2f}")
        print(f"Top 5%: RM{top_5:,.2f}")

    # 3. [span_25](start_span)Plotting One Sample Path[span_25](end_span)
    print("\nGenerating plot for one sample path...")
    plt.figure(figsize=(10,6))
    
    for strat in ['A', 'B', 'C']:
        _, history = run_simulation(strat, return_history=True)
        # Unzip dates and values
        dates = [h[0] for h in history]
        values = [h[1] for h in history]
        plt.plot(dates, values, label=f'Strategy {strat}')
        
    plt.title("Portfolio Value Over Time (Sample Run)")
    plt.xlabel("Date")
    plt.ylabel("Portfolio Value (RM)")
    plt.legend()
    plt.grid(True)
    plt.savefig("portfolio_sample_path.png")
