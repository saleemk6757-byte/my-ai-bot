import os
import sys
import time
import MetaTrader5 as mt5

# Internal absolute paths fix karna path safety k liye
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from execute_trade import place_market_order
from smc_analyzer import analyze_smc
from advance_smc_analyzer import analyze_advanced_smc, get_high_low_data
from ai_news_engine import analyze_news_sentiment

def load_config():
    """Config file read kar k dynamic authentication pass karne k liye"""
    config = {}
    if os.path.exists("config.txt"):
        with open("config.txt", "r") as f:
            for line in f:
                if "=" in line and not line.startswith("#"):
                    k, v = line.strip().split("=", 1)
                    config[k.strip()] = v.strip()
    return config

def run_trading_bot(symbol, timeframe):
    print(f"\n[BOT ACTIVE] Monitoring {symbol} under dynamic login context...")
    
    df = get_high_low_data(symbol, timeframe, count=150)
    if df is None:
        print("Data nahi mil saka, aglay turn ka wait karte hain.")
        return

    gaps, obs = analyze_smc(df)
    sweeps, structures = analyze_advanced_smc(df)
    _ = gaps 

    tick = mt5.symbol_info_tick(symbol)
    if tick is None:
        return
    current_price = tick.ask
    print(f"Current Price: {current_price:.2f}")

    # AI News Scan
    live_headline = "US inflation drops unexpectedly, sparking gold rally rumors"
    news_sentiment, news_score = analyze_news_sentiment(live_headline)
    print(f"AI News Sentiment: {news_sentiment} (Score: {news_score:.2f})")

    last_structure = structures[-1]['Type'] if structures else ""
    last_sweep = sweeps[-1]['Type'] if sweeps else ""

    # BUY Verification
    if ("Bullish" in last_structure or "Bullish" in last_sweep) and "BULLISH" in news_sentiment:
        for ob in obs[-3:]:
            if ob['type'] == "Bullish OB (Whale Buy)" and (ob['bottom'] <= current_price <= ob['top']):
                print("🔥 AI SIGNAL: Technical & News Confluence! Executing Auto BUY on User MT5 Account...")
                place_market_order(symbol=symbol, order_type="BUY", lot_size=0.01, sl_distance=2.0, tp_distance=4.0)
                return

    # SELL Verification
    if ("Bearish" in last_structure or "Bearish" in last_sweep) and "BEARISH" in news_sentiment:
        for ob in obs[-3:]:
            if ob['type'] == "Bearish OB (Whale Sell)" and (ob['bottom'] <= current_price <= ob['top']):
                print("💥 AI SIGNAL: Technical & News Confluence! Executing Auto SELL on User MT5 Account...")
                place_market_order(symbol=symbol, order_type="SELL", lot_size=0.01, sl_distance=2.0, tp_distance=4.0)
                return

    print("ℹ AI Decision: Market confirmation zone mein nahi hai. No trade taken.")

if __name__ == "__main__":
    bot_symbol = "XAUUSD"
    bot_timeframe = mt5.TIMEFRAME_M15
    
    config = load_config()
    login_id = int(config.get("mt5_login", 0))
    password = config.get("mt5_password", "")
    server = config.get("mt5_server", "")
    
    try:
        while True:
            # Automatic routing connection check
            if not mt5.initialize(login=login_id, password=password, server=server):
                print("❌ Config initialization to client MT5 failed! Retrying...")
                time.sleep(10)
                continue
                
            run_trading_bot(bot_symbol, bot_timeframe)
            mt5.shutdown()
            
            print("Sleeping for 30 seconds...")
            time.sleep(30)
            print("=" * 60)
            
    except KeyboardInterrupt:
        print("\nBot turned OFF successfully.")