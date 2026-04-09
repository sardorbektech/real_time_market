# anomaly_detection.py
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

class AnomalyDetector:
    """Narx o'zgarishlarida anomaliya topish"""

    @staticmethod
    def detect_price_jump(current_price, historical_prices, threshold=5):
        """
        Xuddi shu paytdagi orta narzni hisoblash va solishtirish
        threshold: 5% dan ortiq o'zgarish = anomaliya
        """
        if len(historical_prices) < 2:
            return False, 0

        avg_price = np.mean(historical_prices[-20:])  # Oxirgi 20 qiymatning o'rtasi
        change_percent = abs((current_price - avg_price) / avg_price) * 100

        is_anomaly = change_percent > threshold
        return is_anomaly, change_percent

    @staticmethod
    def detect_volume_spike(current_volume, historical_volumes, threshold=150):
        """
        Trading hajmida keskin o'zgarish
        threshold: 150% - normaldan yuqori
        """
        if len(historical_volumes) < 2:
            return False, 0

        avg_volume = np.mean(historical_volumes[-20:])
        spike_percent = (current_volume / avg_volume) * 100 if avg_volume > 0 else 0

        is_anomaly = spike_percent > threshold
        return is_anomaly, spike_percent

    @staticmethod
    def calculate_volatility(prices):
        """Volatillik (bahalashtirish)"""
        if len(prices) < 2:
            return 0
        returns = np.diff(prices) / prices[:-1]
        return np.std(returns) * 100