import sys
import nltk

# NLTK data check aur safe download
try:
    nltk.data.find('sentiment/vader_lexicon.zip')
except LookupError:
    nltk.download('vader_lexicon', quiet=True)

# Linter warning ko bypass karne k liye runtime import
from nltk.sentiment.vader import SentimentIntensityAnalyzer

def analyze_news_sentiment(headline):
    """AI engine jo headline read kar k score batayega"""
    sia = SentimentIntensityAnalyzer()
    
    custom_words = {
        'inflation rises': -1.5, 
        'inflation falls': 1.5,  
        'rate cut': 2.0,         
        'rate hike': -2.0,       
        'fed hawkish': -1.2,
        'fed dovish': 1.2
    }
    sia.lexicon.update(custom_words)
    score = sia.polarity_scores(headline)['compound']
    
    if score >= 0.05:
        return "BULLISH ↗", score
    elif score <= -0.05:
        return "BEARISH ↘", score
    else:
        return "NEUTRAL ➔", score