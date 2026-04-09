# app.py - Streamlit Main Application
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import asyncio
from datetime import datetime, timedelta
import numpy as np
from data_processor import DataProcessor
from sentiment_analysis import SentimentAnalyzer
import yfinance as yf

# Page Configuration
st.set_page_config(
    page_title="📊 Real-Time Market Monitor",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS Styling
st.markdown("""
    <style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        margin: 10px 0;
    }
    .alert-high {
        background-color: #ff4b4b;
        color: white;
        padding: 10px;
        border-radius: 5px;
    }
    .alert-medium {
        background-color: #ffa500;
        color: white;
        padding: 10px;
        border-radius: 5px;
    }
    .sentiment-positive {
        color: green;
        font-weight: bold;
    }
    .sentiment-negative {
        color: red;
        font-weight: bold;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize Session State
if 'processor' not in st.session_state:
    st.session_state.processor = DataProcessor()
if 'last_update' not in st.session_state:
    st.session_state.last_update = datetime.now()
if 'price_data' not in st.session_state:
    st.session_state.price_data = {}

# Sidebar
st.sidebar.title("⚙️ Sozlamalar")

# Symbol Selection
default_symbols = ['AAPL', 'GOOGL', 'MSFT', 'TSLA', 'AMZN']
selected_symbols = st.sidebar.multiselect(
    "📌 Stock Symbollarini Tanlang:",
    options=['AAPL', 'GOOGL', 'MSFT', 'TSLA', 'AMZN', 'NVDA', 'META', 'NFLX', 'UBER', 'SPOT'],
    default=default_symbols
)

# Refresh Interval
refresh_interval = st.sidebar.slider(
    "🔄 Refresh Interval (soniya):",
    min_value=10,
    max_value=300,
    value=30,
    step=10
)

# Alert Threshold
alert_threshold = st.sidebar.slider(
    "⚠️ Narx O'zgarish Threshold (%):",
    min_value=1,
    max_value=20,
    value=5,
    step=1
)

# Main Title
st.title("📊 Real-Time Market Monitoring Agent")
st.markdown("---")

# Auto-refresh
st.write(f"⏰ Last Update: {st.session_state.last_update.strftime('%H:%M:%S')}")

# Create tabs
tab1, tab2, tab3, tab4 = st.tabs([
    "📈 Live Prices",
    "🚨 Alerts",
    "📰 Market News",
    "📊 Economic Indicators"
])

# ============== TAB 1: LIVE PRICES ==============
with tab1:
    st.subheader("💹 Real-Time Stock Prices")

    if selected_symbols:
        # Create columns for metrics
        cols = st.columns(len(selected_symbols) if len(selected_symbols) <= 5 else 5)

        for idx, symbol in enumerate(selected_symbols):
            col = cols[idx % 5]

            try:
                # Get current data using yfinance
                ticker = yf.Ticker(symbol)
                hist = ticker.history(period='1d')

                if not hist.empty:
                    current_price = ticker.info.get('currentPrice', 0)
                    change_percent = ticker.info.get('regularMarketChangePercent', 0)
                    volume = ticker.info.get('volume', 0)

                    # Cache for anomaly detection
                    if symbol not in st.session_state.price_data:
                        st.session_state.price_data[symbol] = []
                    st.session_state.price_data[symbol].append(current_price)

                    # Determine color
                    color = "🟢" if change_percent >= 0 else "🔴"

                    with col:
                        st.metric(
                            label=f"{symbol}",
                            value=f"${current_price:.2f}",
                            delta=f"{change_percent:+.2f}%",
                            delta_color="normal"
                        )
            except Exception as e:
                with col:
                    st.warning(f"{symbol}: API error")

        # Real-time Chart
        st.subheader("📈 Chart (Last 30 Days)")

        if len(selected_symbols) > 0:
            # Get historical data
            end_date = datetime.now()
            start_date = end_date - timedelta(days=30)

            chart_data = yf.download(
                selected_symbols[0],
                start=start_date,
                end=end_date,
                progress=False
            )

            # Plotly Chart
            fig = go.Figure()

            for symbol in selected_symbols[:3]:  # Limit to 3 symbols for clarity
                try:
                    data = yf.download(symbol, start=start_date, end=end_date, progress=False)
                    fig.add_trace(go.Scatter(
                        x=data.index,
                        y=data['Close'],
                        mode='lines',
                        name=symbol,
                        hovertemplate=f"{symbol}: $%{{y:.2f}}<extra></extra>"
                    ))
                except:
                    pass

            fig.update_layout(
                title="Stock Price Trends",
                xaxis_title="Date",
                yaxis_title="Price ($)",
                hovermode='x unified',
                height=400,
                template="plotly_white"
            )

            st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("⚠️ Iltimos, kamida bitta stock symbolini tanlang!")

# ============== TAB 2: ALERTS ==============
with tab2:
    st.subheader("🚨 Active Alerts")

    if len(st.session_state.processor.alerts) > 0:
        alerts_df = pd.DataFrame(st.session_state.processor.alerts)

        # Color alerts by severity
        def color_severity(row):
            if row['severity'] == 'HIGH':
                return ['background-color: #ff4b4b'] * len(row)
            elif row['severity'] == 'MEDIUM':
                return ['background-color: #ffa500'] * len(row)
            return [''] * len(row)

        styled_alerts = alerts_df.style.apply(color_severity, axis=1)
        st.dataframe(styled_alerts, use_container_width=True)
    else:
        st.info("✅ Hali hech qanday alert yo'q")

# ============== TAB 3: MARKET NEWS ==============
with tab3:
    st.subheader("📰 Market News with Sentiment")

    if selected_symbols:
        st.write(f"Loading news for: {', '.join(selected_symbols)}")

        # Example news items (would be fetched from API in production)
        sample_news = [
            {
                'symbol': 'AAPL',
                'title': 'Apple Launches New AI Features',
                'source': 'TechCrunch',
                'sentiment': 'positive',
                'score': 0.85
            },
            {
                'symbol': 'GOOGL',
                'title': 'Google Faces Regulatory Challenges',
                'source': 'Reuters',
                'sentiment': 'negative',
                'score': 0.72
            }
        ]

        for news in sample_news:
            col1, col2 = st.columns([4, 1])

            with col1:
                st.write(f"**{news['symbol']}**: {news['title']}")
                st.caption(f"📍 {news['source']}")

            with col2:
                if news['sentiment'] == 'positive':
                    st.success(f"😊 {news['sentiment'].upper()}")
                elif news['sentiment'] == 'negative':
                    st.error(f"😞 {news['sentiment'].upper()}")
                else:
                    st.info(f"😐 {news['sentiment'].upper()}")

            st.divider()

# ============== TAB 4: ECONOMIC INDICATORS ==============
with tab4:
    st.subheader("📊 Global Economic Indicators")

    try:
        indicators_data = {
            'Index': ['S&P 500', 'Dow Jones', 'Nasdaq 100', 'VIX (Volatility)'],
            'Value': [4500.00, 35000.00, 16000.00, 18.50],
            'Change (%)': [+2.15, +1.85, +3.20, -5.30]
        }

        indicators_df = pd.DataFrame(indicators_data)
        st.dataframe(indicators_df, use_container_width=True, hide_index=True)

        # Visualization
        fig = go.Figure(data=[
            go.Bar(
                x=indicators_data['Index'],
                y=indicators_data['Change (%)'],
                marker_color=['green' if x > 0 else 'red' for x in indicators_data['Change (%)']]
            )
        ])

        fig.update_layout(
            title="Daily Index Changes",
            xaxis_title="Index",
            yaxis_title="Change (%)",
            height=400,
            template="plotly_white"
        )

        st.plotly_chart(fig, use_container_width=True)

    except Exception as e:
        st.error(f"Error loading indicators: {e}")

# Auto-refresh functionality
st.markdown("---")
st.write("💡 Tip: Sahifa avtomatik ravishda har 30 soniyada yanglanadi")

# Refresh trigger
if st.button("🔄 Refresh Now", key="refresh_btn"):
    st.rerun()

# Session state management
time_now = datetime.now()
if (time_now - st.session_state.last_update).seconds > refresh_interval:
    st.session_state.last_update = time_now
    st.rerun()