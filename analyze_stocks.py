import sqlite3
import pandas as pd

def analyze_stocks():
    conn = sqlite3.connect('stocks.db')
    
    print("="*60)
    print("📊 STOCK MARKET ANALYSIS")
    print("="*60)
    
    # Get latest price for EACH stock
    query = """
        SELECT 
            symbol,
            price,
            change_pct,
            timestamp
        FROM raw_stock_prices 
        WHERE (symbol, timestamp) IN (
            SELECT symbol, MAX(timestamp)
            FROM raw_stock_prices
            GROUP BY symbol
        )
        ORDER BY price DESC
    """
    latest = pd.read_sql(query, conn)
    
    print("\n📈 LATEST PRICES:")
    print(latest.to_string(index=False))
    
    # Get all data for statistics
    all_data = pd.read_sql("SELECT * FROM raw_stock_prices", conn)
    
    # Summary statistics
    print("\n📊 SUMMARY STATISTICS:")
    stats = all_data.groupby('symbol').agg({
        'price': ['min', 'max', 'mean', 'count']
    }).round(2)
    print(stats)
    
    # Best and worst performers
    if not latest.empty:
        best = latest.loc[latest['change_pct'].idxmax()]
        worst = latest.loc[latest['change_pct'].idxmin()]
        
        print(f"\n🏆 BEST PERFORMER: {best['symbol']} (+{best['change_pct']:.2f}%)")
        print(f"📉 WORST PERFORMER: {worst['symbol']} ({worst['change_pct']:.2f}%)")
    
    # Average price
    avg_price = all_data['price'].mean()
    print(f"\n💰 AVERAGE PRICE: ${avg_price:.2f}")
    
    # Volatility
    volatility = all_data.groupby('symbol')['price'].std().sort_values(ascending=False)
    print("\n📉 VOLATILITY (Standard Deviation):")
    print(volatility)
    
    conn.close()

if __name__ == "__main__":
    analyze_stocks()