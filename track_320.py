import sqlite3
import pandas as pd
from datetime import datetime
import smtplib
# Send email when stocks cross $320

def track_stocks_vs_320():
    conn = sqlite3.connect('stocks.db')
    
    # Get latest price for EACH stock using a subquery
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
        ORDER BY symbol
    """
    df = pd.read_sql(query, conn)
    
    # Add status and distance columns
    df['status'] = df['price'].apply(lambda x: 'Above' if x > 320 else 'Below' if x < 320 else 'At')
    df['distance'] = df['price'] - 320
    
    # Create report
    print("="*60)
    print(f"📊 MARKET REPORT - {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print("="*60)
    print(df[['symbol', 'price', 'status', 'distance']].to_string(index=False))
    print("="*60)
    
    # Summary
    above = len(df[df['price'] > 320])
    below = len(df[df['price'] < 320])
    at = len(df[df['price'] == 320])
    
    print(f"\n📈 Above $320: {above} stocks")
    print(f"📉 Below $320: {below} stocks")
    print(f"⚖️ At $320: {at} stocks")
    
    # Show closest to 320
    closest = df.iloc[(df['price'] - 320).abs().argsort()[:3]]
    print("\n🎯 Closest to $320:")
    print(closest[['symbol', 'price', 'distance']].to_string(index=False))
    
    # Save report
    report_file = f'status_report_{datetime.now().strftime("%Y%m%d_%H%M")}.csv'
    df.to_csv(report_file, index=False)
    print(f"\n✅ Report saved to {report_file}")
    
    conn.close()
    return df

if __name__ == "__main__":
    track_stocks_vs_320()