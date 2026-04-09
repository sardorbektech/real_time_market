# sentiment_analysis.py
from anthropic import Anthropic

class SentimentAnalyzer:
    """Claude AI bilan sentiment tahlili"""

    def __init__(self):
        self.client = Anthropic()

    def analyze_news_sentiment(self, news_title, summary):
        """Yangilik maqsad va mazmuni asosida sentiment"""
        prompt = f"""
        Ushbu yangilik uchun sentiment analizi qil (Positive/Negative/Neutral):

        Sarlavha: {news_title}
        Xulosa: {summary}

        Javobni JSON formatida ber:
        {{"sentiment": "positive/negative/neutral", "score": 0.0-1.0, "reason": "..."}}
        """

        message = self.client.messages.create(
            model="claude-opus-4-1",
            max_tokens=200,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )

        return message.content[0].text