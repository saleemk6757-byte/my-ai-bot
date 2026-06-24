import MetaTrader5 as mt5
import pandas as pd
import time
import os
import sys
import json
from datetime import datetime

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from smc_analyzer import analyze_smc
from advance_smc_analyzer import analyze_advanced_smc

def write_smc_data_to_file(gaps, obs, sweeps, structures, folder_path):
    """SMC Arrays ko MT5 Sandbox standard k mutabiq text file mein transfer karne ka function"""
    file_path = os.path.join(folder_path, "smc_data.txt")
    
    payload = {
        "obs": [],
        "gaps": [],
        "structures": [],
        "sweeps": []
    }
    
    # Format Order Blocks
    if obs:
        for ob in obs[-5:]:
            payload["obs"].append({
                "type": str(ob['type']),
                "time": int(ob['time'].timestamp()),
                "top": float(ob['top']),
                "bottom": float(ob['bottom'])
            })
            
    # Format FVGs
    if gaps:
        for gap in gaps[-5:]:
            payload["gaps"].append({
                "type": str(gap['type']),
                "time": int(gap['time'].timestamp()),
                "top": float(gap['top']),
                "bottom": float(gap['bottom'])
            })
            
    # Format BOS / CHoCH
    if structures:
        for s in structures[-5:]:
            payload["structures"].append({
                "type": str(s.get('Type', s.get('type', 'BOS'))),
                "time": int(s.get('Time', s.get('time', datetime.now())).timestamp()),
                "price": float(s.get('Price', s.get('price', 0.0)))
            })
            
    # Format Sweeps
    if sweeps:
        for sw in sweeps[-5:]:
            payload["sweeps"].append({
                "type": str(sw.get('Type', sw.get('type', 'Sweep'))),
                "time": int(sw.get('Time', sw.get('time', datetime.now())).timestamp()),
                "price": float(sw.get('Price', sw.get('price', 0.0)))
            })

    # JSON formatted text save karein taake MQL5 aaram se parse kar sake
    with open(file_path, "w") as f:
        json.dump(payload, f)

def main():
    SYMBOL = "XAUUSD"
    TIMEFRAME = mt5.TIMEFRAME_M15  
    CANDLES_COUNT = 150

    print("🚀 New System: Python Data Writer Engine Starting...")
    if not mt5.initialize():
        print("❌ MT5 Initialize Failed!")
        return

    # MT5 Common Files Directory dhoondte hain jahan MQL5 reads kar sakta hai
    # Windows standard AppData path for MT5 Common Files:
    appdata = os.getenv('APPDATA')
    mt5_common_path = os.path.join(appdata, "MetaQuotes", "Terminal", "Common", "Files")
    
    # Agar directory nahi bani hui toh bana dein
    os.makedirs(mt5_common_path, exist_ok=True)
    print(f"📂 Shared Bridge Directory: {mt5_common_path}")

    try:
        while True:
            rates = mt5.copy_rates_from_pos(SYMBOL, TIMEFRAME, 0, CANDLES_COUNT)
            if rates is not None and len(rates) > 0:
                df = pd.DataFrame(rates)
                df['time'] = pd.to_datetime(df['time'], unit='s')
                
                gaps, obs = analyze_smc(df)
                sweeps, structures = analyze_advanced_smc(df)
                
                # File write karein common folder mein
                write_smc_data_to_file(gaps, obs, sweeps, structures, mt5_common_path)
                print(f"💾 [BRIDGE] SMC Metrics exported successfully at {datetime.now().strftime('%H:%M:%S')}")
            else:
                print("🔄 Waiting for data...")
            time.sleep(5)
    except KeyboardInterrupt:
        print("\n🛑 Stopped.")
        mt5.shutdown()

if __name__ == "__main__":
    main()