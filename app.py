import streamlit as st
import sqlite3
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import os
import subprocess

# Page config
st.set_page_config(
    page_title="Market Sentinel",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Title
st.title("📊 Market Sentinel - Real-Time Stock Dashboard")
st.markdown(f"*Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*")

# Sidebar
st.sidebar.header("📈 Controls")

# --- Functions ---

@st.cache_data(ttl=60)
def get_data():
    """Fetch data from database"""
    if not os.path.exists('stocks.db'):
        return None
    
    conn = sqlite3.connect('stocks.db')
    
    # Get latest prices
    latest_query = """
        SELECT symbol, price, change_pct, timestamp
        FROM raw_stock_prices 
        WHERE (symbol, timestamp) IN (
            SELECT symbol, MAX(timestamp)
            FROM raw_stock_prices
            GROUP BY symbol
        )
        ORDER BY price DESC
    """
    latest = pd.read_sql(latest_query, conn)
    
    # Get all historical data
    history = pd.read_sql("SELECT * FROM raw_stock_prices ORDER BY timestamp", conn)
    
    conn.close()
    return latest, history

def run_pipeline():
    """Run the data pipeline"""
    with st.spinner("🔄 Fetching latest stock data..."):
        try:
            result = subprocess.run(
                ["python", "simple_pipeline.py"],
                capture_output=True,
                text=True,
                timeout=30
            )
            st.success("✅ Data updated successfully!")
            st.cache_data.clear()
            return True
        except Exception as e:
            st.error(f"❌ Error: {e}")
            return False

def create_price_chart(history):
    """Create interactive price chart"""
    fig = go.Figure()
    
    for symbol in history['symbol'].unique():
        df = history[history['symbol'] == symbol]
        fig.add_trace(go.Scatter(
            x=df['timestamp'],
            y=df['price'],
            name=symbol,
            mode='lines+markers',
            line=dict(width=2),
            marker=dict(size=4)
        ))
    
    # Add $320 reference line
    fig.add_hline(y=320, line_dash="dash", line_color="red", 
                  annotation_text="$320 Level")
    
    fig.update_layout(
        title="📈 Stock Price Trends",
        xaxis_title="Time",
        yaxis_title="Price ($)",
        hovermode='x unified',
        template='plotly_white',
        height=400
    )
    return fig

def create_performance_chart(latest):
    """Create performance bar chart"""
    colors = ['green' if x > 0 else 'red' for x in latest['change_pct']]
    
    fig = go.Figure(data=[
        go.Bar(
            x=latest['symbol'],
            y=latest['change_pct'],
            marker_color=colors,
            text=latest['change_pct'].round(2),
            textposition='outside',
            textfont=dict(size=12)
        )
    ])
    
    fig.add_hline(y=0, line_dash="solid", line_color="black", line_width=1)
    
    fig.update_layout(
        title="📊 Today's Performance (%)",
        xaxis_title="Symbol",
        yaxis_title="Change %",
        template='plotly_white',
        height=300
    )
    return fig

def create_320_chart(latest):
    """Create distance from $320 chart"""
    latest['distance'] = latest['price'] - 320
    colors = ['green' if x > 0 else 'red' for x in latest['distance']]
    
    fig = go.Figure(data=[
        go.Bar(
            x=latest['symbol'],
            y=latest['distance'],
            marker_color=colors,
            text=latest['distance'].round(2),
            textposition='outside',
            textfont=dict(size=12)
        )
    ])
    
    fig.add_hline(y=0, line_dash="solid", line_color="black", line_width=1)
    
    fig.update_layout(
        title="🎯 Distance from $320 Level",
        xaxis_title="Symbol",
        yaxis_title="Distance ($)",
        template='plotly_white',
        height=300
    )
    return fig

# --- Main App ---

# Refresh button
if st.sidebar.button("🔄 Refresh Data", type="primary"):
    if run_pipeline():
        st.rerun()

# Show data
data = get_data()

if data is None:
    st.warning("⚠️ No data found! Click 'Refresh Data' to fetch stock prices.")
    
    # Quick setup button
    if st.button("🚀 Run Initial Setup"):
        run_pipeline()
        st.rerun()
else:
    latest, history = data
    
    # KPI Cards
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("📈 Total Stocks", len(latest))
    
    with col2:
        above = len(latest[latest['price'] > 320])
        st.metric("🟢 Above $320", above)
    
    with col3:
        below = len(latest[latest['price'] < 320])
        st.metric("🔴 Below $320", below)
    
    with col4:
        best = latest.loc[latest['change_pct'].idxmax()]
        st.metric("🏆 Best Performer", 
                  f"{best['symbol']} ({best['change_pct']:.2f}%)")
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.plotly_chart(create_price_chart(history), use_container_width=True)
    
    with col2:
        st.plotly_chart(create_performance_chart(latest), use_container_width=True)
    
    # Second row
    col3, col4 = st.columns(2)
    
    with col3:
        st.plotly_chart(create_320_chart(latest), use_container_width=True)
    
    with col4:
        st.subheader("📋 Market Snapshot")
        st.dataframe(
            latest[['symbol', 'price', 'change_pct']].style.format({
                'price': '${:.2f}',
                'change_pct': '{:.2f}%'
            }),
            use_container_width=True,
            height=300
        )
    
    # Historical data section
    st.subheader("📜 Historical Data")
    st.dataframe(history, use_container_width=True)
    
    # Export options
    st.subheader("💾 Export Data")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📥 Download as CSV"):
            csv = history.to_csv(index=False)
            st.download_button(
                label="📥 Download CSV",
                data=csv,
                file_name=f"stock_data_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )
    
    with col2:
        if st.button("📊 Download Excel"):
            history.to_excel('stock_data.xlsx', index=False)
            with open('stock_data.xlsx', 'rb') as f:
                st.download_button(
                    label="📥 Download Excel",
                    data=f,
                    file_name=f"stock_data_{datetime.now().strftime('%Y%m%d')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
    
    with col3:
        if st.button("📸 Dashboard Image"):
            st.info("Use screenshot or save the dashboard as PNG")

# Footer
st.sidebar.markdown("---")
st.sidebar.markdown("### 📊 Market Sentinel")
st.sidebar.markdown(f"*v1.0 - {datetime.now().year}*")
st.sidebar.markdown("Built with ❤️ using Streamlit")