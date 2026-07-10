import requests
import pandas as pd
import sqlite3
import time
import os
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

def fetch_stock_data():
    api_key = os.getenv('FINNHUB_API_KEY')
    if not api_key:
        print("❌ FINNHUB_API_KEY not found in .env file!")
        return None
    
    base_url = 'https://finnhub.io/api/v1'
    stocks = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'META', 'NVDA']
    
    quotes = []
    for symbol in stocks:
        url = f'{base_url}/quote'
        params = {'symbol': symbol, 'token': api_key}
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if 'c' not in data or data['c'] == 0:
                print(f"⚠️ No data for {symbol}, skipping...")
                continue
            
            quotes.append({
                'symbol': symbol,
                'price': data.get('c', 0),
                'high': data.get('h', 0),
                'low': data.get('l', 0),
                'open': data.get('o', 0),
                'change': data.get('d', 0),
                'change_pct': data.get('dp', 0),
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            })
            print(f"✅ Fetched {symbol}: ${data.get('c', 0)} ({data.get('dp', 0):.2f}%)")
            time.sleep(1.5)
        except Exception as e:
            print(f"❌ Error fetching {symbol}: {e}")
    
    return pd.DataFrame(quotes)

def create_schema(conn):
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS raw_stock_prices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol TEXT NOT NULL,
            price REAL,
            high REAL,
            low REAL,
            open REAL,
            change REAL,
            change_pct REAL,
            timestamp TEXT NOT NULL,
            ingestion_time TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    print("✅ Schema created successfully!")

def main():
    print("🚀 Starting Market Sentinel Pipeline...")
    print("-" * 50)
    
    # 1. Fetch data
    print("\n📊 Fetching stock data...")
    df = fetch_stock_data()
    
    if df is None or df.empty:
        print("❌ No data fetched. Check your API key.")
        return
    
    # 2. Show prices
    print("\n📊 Current Market Snapshot:")
    print(df[['symbol', 'price', 'change_pct']].to_string(index=False))
    
    # 3. Save to CSV
    os.makedirs('data', exist_ok=True)
    csv_file = f"data/stock_prices_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    df.to_csv(csv_file, index=False)
    print(f"💾 Saved to {csv_file}")
    
    # 4. Load to SQLite
    print("\n📦 Loading to SQLite...")
    conn = sqlite3.connect('stocks.db')
    create_schema(conn)
    df.to_sql('raw_stock_prices', conn, if_exists='append', index=False)
    print(f"✅ Loaded {len(df)} records to SQLite")
    
    # 5. Show summary
    print("\n📈 Latest Prices from Database:")
    latest = pd.read_sql("""
        SELECT DISTINCT 
            symbol, price, change_pct, timestamp
        FROM raw_stock_prices 
        WHERE timestamp = (
            SELECT MAX(timestamp) 
            FROM raw_stock_prices AS t2 
            WHERE t2.symbol = raw_stock_prices.symbol
        )
    """, conn)
    print(latest.to_string(index=False))
    
    conn.close()
    print("\n✅ Pipeline completed successfully!")

if __name__ == "__main__":
    main()