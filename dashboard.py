import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime

def create_dashboard():
    conn = sqlite3.connect('stocks.db')
    
    # Get latest prices for EACH stock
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
    
    # Get all data for trends
    all_data = pd.read_sql("SELECT * FROM raw_stock_prices ORDER BY timestamp", conn)
    
    # Create dashboard
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    # Top Left: Price Trends
    ax1 = axes[0, 0]
    for symbol in all_data['symbol'].unique():
        symbol_data = all_data[all_data['symbol'] == symbol]
        ax1.plot(symbol_data['timestamp'], symbol_data['price'], 
                marker='o', label=symbol, linewidth=2, markersize=4)
    ax1.axhline(y=320, color='red', linestyle='--', linewidth=2, label='$320 Level')
    ax1.set_title('📈 Stock Price Trends', fontsize=12)
    ax1.set_xlabel('Time')
    ax1.set_ylabel('Price ($)')
    ax1.legend(loc='upper left')
    ax1.grid(True, alpha=0.3)
    ax1.tick_params(axis='x', rotation=45)
    
    # Top Right: Current Performance
    ax2 = axes[0, 1]
    colors = ['green' if x > 0 else 'red' for x in latest['change_pct']]
    bars = ax2.bar(latest['symbol'], latest['change_pct'], color=colors)
    ax2.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
    ax2.set_title('📊 Today\'s Performance (%)', fontsize=12)
    ax2.set_ylabel('Change %')
    ax2.grid(True, alpha=0.3, axis='y')
    
    # Add value labels
    for bar, v in zip(bars, latest['change_pct']):
        ax2.text(bar.get_x() + bar.get_width()/2, v + 0.1 if v > 0 else v - 0.5, 
                f'{v:.2f}%', ha='center', va='bottom' if v > 0 else 'top', fontsize=9)
    
    # Bottom Left: Distance from $320
    ax3 = axes[1, 0]
    latest['distance'] = latest['price'] - 320
    colors = ['green' if x > 0 else 'red' for x in latest['distance']]
    bars = ax3.bar(latest['symbol'], latest['distance'], color=colors)
    ax3.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
    ax3.set_title('🎯 Distance from $320 Level', fontsize=12)
    ax3.set_ylabel('Distance ($)')
    ax3.grid(True, alpha=0.3, axis='y')
    
    # Add value labels
    for bar, v in zip(bars, latest['distance']):
        ax3.text(bar.get_x() + bar.get_width()/2, v + 0.1 if v > 0 else v - 0.5, 
                f'${v:.2f}', ha='center', va='bottom' if v > 0 else 'top', fontsize=9)
    
    # Bottom Right: Summary Table
    ax4 = axes[1, 1]
    ax4.axis('tight')
    ax4.axis('off')
    
    summary_data = latest[['symbol', 'price', 'change_pct']].copy()
    summary_data['change_pct'] = summary_data['change_pct'].apply(lambda x: f'{x:.2f}%')
    summary_data['price'] = summary_data['price'].apply(lambda x: f'${x:.2f}')
    
    table = ax4.table(cellText=summary_data.values, 
                     colLabels=['Symbol', 'Price', 'Change'],
                     cellLoc='center', loc='center',
                     colWidths=[0.15, 0.2, 0.2])
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1.2, 1.5)
    ax4.set_title('📋 Market Snapshot', fontsize=12)
    
    plt.tight_layout()
    plt.savefig('full_dashboard.png', dpi=150, bbox_inches='tight')
    print("✅ Dashboard saved as 'full_dashboard.png'")
    plt.show()
    
    conn.close()

if __name__ == "__main__":
    create_dashboard()