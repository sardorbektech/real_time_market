# data_processor.py
import pandas as pd
from datetime import datetime, timedelta
import asyncio
from api_service import AlphaVantageAPI, NewsAPI, YahooFinanceAPI, EconomicIndicators
from anomaly_detection import AnomalyDetector

class DataProcessor:
    """Real-time ma'lumotlarni qayta ishlash"""

    def __init__(self):
        self.alpha_vantage = AlphaVantageAPI()
        self.news_api = NewsAPI()
        self.anomaly_detector = AnomalyDetector()
        self.price_history = {}  # Symbol -> [prices]
        self.alerts = []

    async def fetch_multi_symbols(self, symbols):
        """Bir nechta symbol uchun narxlarni bir vaqtda olish"""
        tasks = [self.alpha_vantage.get_quote(symbol) for symbol in symbols]
        results = await asyncio.gather(*tasks)
        return results

    def process_price_data(self, symbol, price_data):
        """Narx ma'lumotlarini ishlash"""
        if symbol not in self.price_history:
            self.price_history[symbol] = []

        quote = price_data.get('Global Quote', {})
        current_price = float(quote.get('05. price', 0))
        change = float(quote.get('09. change', 0))
        change_percent = float(quote.get('10. change percent', '0').replace('%', ''))

        self.price_history[symbol].append(current_price)

        # Anomaliya tekshirish
        is_anomaly, change_pct = self.anomaly_detector.detect_price_jump(
            current_price,
            self.price_history[symbol]
        )

        if is_anomaly:
            self.alerts.append({
                'timestamp': datetime.now(),
                'symbol': symbol,
                'type': 'PRICE_ANOMALY',
                'price': current_price,
                'change_percent': change_pct,
                'severity': 'HIGH' if change_pct > 10 else 'MEDIUM'
            })

        return {
            'symbol': symbol,
            'price': current_price,
            'change': change,
            'change_percent': change_percent,
            'anomaly': is_anomaly
        }

    async def get_news_for_symbols(self, symbols):
        """Barcha symbollar uchun yangiliklar"""
        all_news = []
        for symbol in symbols:
            news = await self.news_api.get_market_news(symbol, limit=3)
            all_news.extend([
                {
                    'symbol': symbol,
                    'title': article.get('title'),
                    'source': article.get('source', {}).get('name'),
                    'url': article.get('url'),
                    'published_at': article.get('publishedAt'),
                    'summary': article.get('description', '')[:200]
                }
                for article in news
            ])
        return all_news

    def get_economic_indicators(self):
        """Iqtisodiy ko'rsatkichlarni olish"""
        return EconomicIndicators.get_major_indicators()