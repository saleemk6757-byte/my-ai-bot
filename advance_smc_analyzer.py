import MetaTrader5 as mt5
import pandas as pd
import sys

def get_high_low_data(symbol, timeframe, count=200):
    if not mt5.initialize():
        print("MT5 Initialize nahi ho saka.")
        sys.exit()
    rates = mt5.copy_rates_from_pos(symbol, timeframe, 0, count)
    mt5.shutdown()
    if rates is None or len(rates) == 0:
        return None
    df = pd.DataFrame(rates)
    df['time'] = pd.to_datetime(df['time'], unit='s')
    return df

def analyze_advanced_smc(df):
    structure_events = []
    liquidity_sweeps = []
    
    # Hum pichle highs/lows ko track karne k liye swing points nikalte hain
    for i in range(5, len(df) - 2):
        current_candle = df.iloc[i]
        
        # Pichli 5 candles ka highest high aur lowest low (Swing Points)
        prev_high = df.iloc[i-5:i]['high'].max()
        prev_low = df.iloc[i-5:i]['low'].min()
        
        # --- 1. LIQUIDITY SWEEP DETECTOR ---
        # High k upar wick gayi par close neechay hui (Buy Stops Hunt)
        if current_candle['high'] > prev_high and current_candle['close'] < prev_high:
            liquidity_sweeps.append({
                "Type": "Bearish Liquidity Sweep (Retail SL Hunted ↗)",
                "Time": current_candle['time'],
                "Price": current_candle['high']
            })
        # Low k neechay wick gayi par close upar hui (Sell Stops Hunt)
        elif current_candle['low'] < prev_low and current_candle['close'] > prev_low:
            liquidity_sweeps.append({
                "Type": "Bullish Liquidity Sweep (Retail SL Hunted ↘)",
                "Time": current_candle['time'],
                "Price": current_candle['low']
            })

        # --- 2. BOS & CHOCH DETECTOR (Body Close required) ---
        # Agar body pichle high k upar close ho jaye
        if current_candle['close'] > prev_high:
            # Check karte hain k kya pichla trend bearish tha? Agar haan toh CHoCH, varna BOS
            # Hamin abhi simple rakhne k liye structure break break points de rahe hain
            structure_events.append({
                "Type": "BOS / CHoCH (Bullish Breakout ↗)",
                "Time": current_candle['time'],
                "Price": current_candle['close']
            })
        elif current_candle['close'] < prev_low:
            structure_events.append({
                "Type": "BOS / CHoCH (Bearish Breakdown ↘)",
                "Time": current_candle['time'],
                "Price": current_candle['close']
            })

    return liquidity_sweeps, structure_events

if __name__ == "__main__":
    symbol = "XAUUSD"
    timeframe = mt5.TIMEFRAME_M15
    
    print(f"Scanning {symbol} M15 for Advanced Structural Concepts (BOS, CHoCH, Liquidity)...")
    df = get_high_low_data(symbol, timeframe, count=200)
    
    if df is not None:
        sweeps, structures = analyze_advanced_smc(df)
        
        print("\n--- Recent Liquidity Sweeps (Whale Manipulation Zones) ---")
        if len(sweeps) == 0:
            print("No liquidity hunts detected.")
        else:
            for sweep in sweeps[-3:]:
                print(f"[{sweep['Type']}] Waqt: {sweep['Time']} | Level: {sweep['Price']:.2f}")
                
        print("\n--- Market Structure Breaks (BOS / CHoCH) ---")
        if len(structures) == 0:
            print("No structure breaks detected.")
        else:
            for struct in structures[-3:]:
                print(f"[{struct['Type']}] Waqt: {struct['Time']} | Broken Level: {struct['Price']:.2f}")
        print("==================================================")