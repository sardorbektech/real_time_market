# api_service.py
import aiohttp
import asyncio
import yfinance as yf
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

class AlphaVantageAPI:
    """Stock price API"""
    def __init__(self):
        self.api_key = os.getenv('ALPHA_VANTAGE_API_KEY')
        self.base_url = "https://www.alphavantage.co/query"

    async def get_intraday_price(self, symbol, interval='1min'):
        """Real-time narx olish"""
        params = {
            'function': 'INTRADAY',
            'symbol': symbol,
            'interval': interval,
            'apikey': self.api_key
        }
        async with aiohttp.ClientSession() as session:
            async with session.get(self.base_url, params=params) as resp:
                return await resp.json()

    async def get_quote(self, symbol):
        """Oxirgi qiymatni olish"""
        params = {
            'function': 'GLOBAL_QUOTE',
            'symbol': symbol,
            'apikey': self.api_key
        }
        async with aiohttp.ClientSession() as session:
            async with session.get(self.base_url, params=params) as resp:
                return await resp.json()


class NewsAPI:
    """Yangiliklar API"""
    def __init__(self):
        self.api_key = os.getenv('NEWS_API_KEY')
        self.base_url = "https://newsapi.org/v2/everything"

    async def get_market_news(self, symbol, limit=5):
        """Bazoga oid yangiliklar"""
        params = {
            'q': symbol,
            'sortBy': 'publishedAt',
            'language': 'en',
            'apiKey': self.api_key
        }
        async with aiohttp.ClientSession() as session:
            async with session.get(self.base_url, params=params) as resp:
                data = await resp.json()
                return data.get('articles', [])[:limit]


class YahooFinanceAPI:
    """Yahoo Finance bilan ishlash"""
    @staticmethod
    def get_historical_data(symbol, period='1y'):
        """Tarixi ma'lumot"""
        ticker = yf.Ticker(symbol)
        hist = ticker.history(period=period)
        return hist

    @staticmethod
    def get_current_price(symbol):
        """Hozirgi narx"""
        ticker = yf.Ticker(symbol)
        return ticker.info.get('currentPrice', None)


class EconomicIndicators:
    """Iqtisodiy ko'rsatkichlar"""
    @staticmethod
    def get_major_indicators():
        """Asosiy ko'rsatkichlar"""
        indicators = {
            'S&P 500': yf.Ticker('^GSPC').info.get('currentPrice'),
            'Dow Jones': yf.Ticker('^DJI').info.get('currentPrice'),
            'Nasdaq': yf.Ticker('^IXIC').info.get('currentPrice'),
            'VIX': yf.Ticker('^VIX').info.get('currentPrice'),
        }
        return indicators