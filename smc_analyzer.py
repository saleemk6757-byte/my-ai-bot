import MetaTrader5 as mt5
import pandas as pd
import sys

def get_historical_candles(symbol, timeframe, count=150):
    if not mt5.initialize():
        print("MT5 Initialize nahi ho saka.")
        sys.exit()

    rates = mt5.copy_rates_from_pos(symbol, timeframe, 0, count)
    mt5.shutdown()
    
    if rates is None or len(rates) == 0:
        print(f"{symbol} ka historical data nahi mil saka.")
        return None
        
    df = pd.DataFrame(rates)
    df['time'] = pd.to_datetime(df['time'], unit='s')
    return df

def analyze_smc(df):
    fvg_list = []
    order_blocks = []
    
    for i in range(2, len(df) - 1):
        # 3 Candles loop for FVG
        c1 = df.iloc[i-1] # Candle 1
        c2 = df.iloc[i]   # Candle 2 (Barhi candle)
        c3 = df.iloc[i+1] # Candle 3
        
        # --- 1. BULLISH FVG & ORDER BLOCK ---
        if c1['high'] < c3['low']:
            gap_size = c3['low'] - c1['high']
            if gap_size > 0.1: 
                fvg_list.append({"type": "BULLISH", "top": c3['low'], "bottom": c1['high'], "time": c2['time']})
                
                # FVG se pehle jo sab se naye red candle thi, usay Order Block check karte hain
                for j in range(i-1, 0, -1):
                    if df.iloc[j]['close'] < df.iloc[j]['open']: # Red Candle
                        order_blocks.append({
                            "type": "Bullish OB (Whale Buy)",
                            "top": df.iloc[j]['high'],
                            "bottom": df.iloc[j]['low'],
                            "time": df.iloc[j]['time']
                        })
                        break

        # --- 2. BEARISH FVG & ORDER BLOCK ---
        elif c1['low'] > c3['high']:
            gap_size = c1['low'] - c3['high']
            if gap_size > 0.1:
                fvg_list.append({"type": "BEARISH", "top": c1['low'], "bottom": c3['high'], "time": c2['time']})
                
                # FVG se pehle jo sab se naye green candle thi, usay Order Block check karte hain
                for j in range(i-1, 0, -1):
                    if df.iloc[j]['close'] > df.iloc[j]['open']: # Green Candle
                        order_blocks.append({
                            "type": "Bearish OB (Whale Sell)",
                            "top": df.iloc[j]['high'],
                            "bottom": df.iloc[j]['low'],
                            "time": df.iloc[j]['time']
                        })
                        break
                
    return fvg_list, order_blocks

if __name__ == "__main__":
    symbol = "XAUUSD"
    timeframe = mt5.TIMEFRAME_M15 
    
    print(f"Analyzing {symbol} M15 for Smart Money Concepts & Order Blocks...")
    df = get_historical_candles(symbol, timeframe, count=150)
    
    if df is not None:
        gaps, obs = analyze_smc(df)
        
        print("\n--- Recent Order Blocks (Whale Footprints) ---")
        if len(obs) == 0:
            print("Koi solid Order Block nahi mila.")
        else:
            for ob in obs[-3:]: # Akhri 3 blocks
                print(f"[{ob['type']}] Waqt: {ob['time']} | Price Zone: {ob['bottom']:.2f} se {ob['top']:.2f}")
                
        print("\n--- Recent Fair Value Gaps ---")
        if len(gaps) == 0:
            print("Abhi koi FVG nahi mila.")
        else:
            for gap in gaps[-3:]: # Akhri 3 gaps
                print(f"[{gap['type']} FVG] Waqt: {gap['time']} | Zone: {gap['bottom']:.2f} se {gap['top']:.2f}")
        print("--------------------------------------------------")