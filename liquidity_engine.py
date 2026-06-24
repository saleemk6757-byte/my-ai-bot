import numpy as np
import pandas as pd

def analyze_liquidity_depth(df):
    """
    Market ke andar area-wise volume, total paisa (Notional Value) 
    aur kitna liquidity hunt hua, usay calculate karne ka advanced engine.
    """
    # FIX: df.empty standard attribute use kiya hai yahan
    if df is None or df.empty or len(df) < 2:
        return {}, []

    # 1. Total Volume aur Price Ranges nikaalte hain (Volume Profile Engine)
    highest_price = df['high'].max()
    lowest_price = df['low'].min()
    
    # Pure range ko 10 barabar Price Nodes/Areas mein divide karte hain
    price_bins = np.linspace(lowest_price, highest_price, 11)
    volume_profile = []
    
    total_market_volume = df['tick_volume'].sum()
    
    for i in range(10):
        bin_low = price_bins[i]
        bin_high = price_bins[i+1]
        bin_center = (bin_low + bin_high) / 2
        
        # Is price area/zone ke andar jitni candles aati hain unka volume jama karein
        zone_mask = (df['close'] >= bin_low) & (df['close'] <= bin_high)
        zone_volume = df.loc[zone_mask, 'tick_volume'].sum()
        
        # Approximate money calculation (Price * Volume as a benchmark for retail exposure)
        approx_money_locked = zone_volume * bin_center
        
        volume_profile.append({
            "area_low": bin_low,
            "area_high": bin_high,
            "center": bin_center,
            "volume": zone_volume,
            "percentage": (zone_volume / total_market_volume * 100) if total_market_volume > 0 else 0,
            "money_stuck_est": approx_money_locked
        })
        
    # Point of Control (POC) - Woh Area jahan sab se zyada logon ka paisa fasa hua hai
    poc_area = max(volume_profile, key=lambda x: x['volume']) if volume_profile else None

    # 2. Liquidity Hunted Volume Engine (Sweeps Validation)
    hunted_zones = []
    
    # Pichli candles ka structural scan for traps
    for i in range(2, len(df)-1):
        # Bullish Stop Hunt / Liquidity Sweep (Candle low goes below previous support but closes higher)
        lookback_low = df['low'].iloc[max(0, i-10):i].min()
        if df['low'].iloc[i] < lookback_low and df['close'].iloc[i] > lookback_low:
            hunt_depth = lookback_low - df['low'].iloc[i]
            hunted_vol = int(df['tick_volume'].iloc[i] * 0.4) # 40% volume wick edge par map hota hai
            hunted_zones.append({
                "type": "Bullish Hunt (Sell Stops Swept)",
                "price_level": lookback_low,
                "hunt_depth_pips": hunt_depth,
                "volume_hunted": hunted_vol,
                "money_hunted_est": hunted_vol * lookback_low,
                "time": df['time'].iloc[i]
            })
            
        # Bearish Stop Hunt / Liquidity Sweep (Candle high breaks previous resistance but closes lower)
        lookback_high = df['high'].iloc[max(0, i-10):i].max()
        if df['high'].iloc[i] > lookback_high and df['close'].iloc[i] < lookback_high:
            hunt_depth = df['high'].iloc[i] - lookback_high
            hunted_vol = int(df['tick_volume'].iloc[i] * 0.4)
            hunted_zones.append({
                "type": "Bearish Hunt (Buy Stops Swept)",
                "price_level": lookback_high,
                "hunt_depth_pips": hunt_depth,
                "volume_hunted": hunted_vol,
                "money_hunted_est": hunted_vol * lookback_high,
                "time": df['time'].iloc[i]
            })

    metrics = {
        "total_volume": int(total_market_volume),
        "poc": poc_area,
        "profile": volume_profile
    }
    
    return metrics, hunted_zones