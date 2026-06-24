import MetaTrader5 as mt5
import pandas as pd
import time
import os
import sys
from datetime import datetime

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from liquidity_engine import analyze_liquidity_depth

def display_live_dashboard(symbol, metrics, hunted_zones, current_price):
    """Terminal clear kar k advanced metrics table form mein show karne ka engine"""
    os.system('cls' if os.name == 'nt' else 'clear')
    
    print("=" * 85)
    print(f"📡 MY_TERMINAL: INSTITUTIONAL LIQUIDITY MAP & AREA VOLUME PROFILE (LIVE)")
    print(f"⏰ UPDATED: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | ASSET: {symbol} | LIVE PRICE: ${current_price:.2f}")
    print("=" * 85)
    
    # 1. MARKET POINT OF CONTROL (POC - Sab se bada trap area)
    if metrics and metrics.get("poc"):
        poc = metrics["poc"]
        print(f"🔥 POINT OF CONTROL (POC): ${poc['center']:.2f} [Logins ka heavy paisa yahan baitha hai]")
        print(f"📊 Volume Share In POC Area: {poc['percentage']:.1f}% of total session volume")
    print("-" * 85)

    # 2. AREA-WISE VOLUME PROFILE (Kahan Kitna Paisa Hai)
    print(f"\n🗺️  [VOLUME PROFILE - PRICE AREA MAP (WHERE THE MONEY IS LOCKED)]")
    print(f"{'Price Zone Range':<28} | {'Volume (Ticks)':<15} | {'Volume %':<10} | {'Est. Capital Exposure':<18}")
    print("-" * 85)
    
    if metrics and metrics.get("profile"):
        # Profile ranges ko reverse loop karte hain taake high price upar aaye aur low price neeche
        for zone in reversed(metrics["profile"]):
            is_poc = "*" if metrics["poc"] and abs(zone["center"] - metrics["poc"]["center"]) < 0.01 else " "
            range_str = f"${zone['area_low']:.2f} - ${zone['area_high']:.2f}{is_poc}"
            print(f" {range_str:<27} | {zone['volume']:<15,} | {zone['percentage']:<9.1f}% | ${zone['money_stuck_est']:<17,.0f}")
            
    # 3. LIQUIDITY HUNTED LOGS (Whale Hunts)
    print(f"\n☠️  [RECENT LIQUIDITY HUNTS / WHALE TRAPS DETECTED]")
    print("-" * 85)
    if hunted_zones and len(hunted_zones) > 0:
        # Latest 3 major hunts dikhayein
        for hunt in hunted_zones[-3:]:
            print(f"🚨 {hunt['type']}")
            print(f"   Level: ${hunt['price_level']:.2f} | Hunted Vol: {hunt['volume_hunted']:,} units | Est. Cash Hunted: ${hunt['money_hunted_est']:,.0f}")
            print(f"   Time of Raid: {hunt['time']}")
            print("   " + "."*40)
    else:
        print(" ⚪ Whales are passive. No heavy retail stop-loss raids detected in recent candles.")

    print("\n" + "=" * 85)
    print("🔄 AI Scanning Order Flow Depth... Press Ctrl+C to Stop Terminal Engine.")

def main():
    SYMBOL = "XAUUSD"
    TIMEFRAME = mt5.TIMEFRAME_M15  
    CANDLES_COUNT = 200 # Zyada candles taake deep profile bane

    print("🔄 Loading AI Liquidity Terminal Engine...")
    if not mt5.initialize():
        print("❌ Connection to MT5 Failed!")
        return

    try:
        while True:
            rates = mt5.copy_rates_from_pos(SYMBOL, TIMEFRAME, 0, CANDLES_COUNT)
            tick = mt5.symbol_info_tick(SYMBOL)
            
            if rates is not None and len(rates) > 0 and tick is not None:
                df = pd.DataFrame(rates)
                df['time'] = pd.to_datetime(df['time'], unit='s')
                
                # Run Liquidity Depth Engine
                metrics, hunted_zones = analyze_liquidity_depth(df)
                
                current_price = tick.ask
                
                # Draw live update on terminal console
                display_live_dashboard(SYMBOL, metrics, hunted_zones, current_price)
            else:
                print("🔄 Waiting for MT5 live tick data packets...")
                
            time.sleep(5)

    except KeyboardInterrupt:
        print("\n🛑 AI Terminal Engine Stopped.")
        mt5.shutdown()

if __name__ == "__main__":
    main()