import MetaTrader5 as mt5
import time
import os
import sys

def clear_screen():
    # Windows k liye 'cls' aur Mac/Linux k liye 'clear' command
    os.system('cls' if os.name == 'nt' else 'clear')

def fetch_live_prices():
    if not mt5.initialize():
        print("MT5 Initialize nahi ho saka.")
        sys.exit()

    symbols = ["XAUUSD", "XAGUSD"]

    try:
        while True:
            # Har dafa naya data dikhane se pehle screen saaf karein
            clear_screen()
            
            print("==================================================")
            print("         LIVE MARKET DATA (STATIC SCREEN)         ")
            print("   [ Rokne k liye apne CMD par Ctrl+C dabayein ]  ")
            print("==================================================")
            print(f"{'SYMBOL':<12} | {'BID (Sell)':<15} | {'ASK (Buy)':<15}")
            print("-" * 50)

            for symbol in symbols:
                tick = mt5.symbol_info_tick(symbol)
                
                if tick is None:
                    print(f"{symbol:<12} | Data nahi mila!")
                    continue
                
                # Live prices
                bid_price = tick.bid
                ask_price = tick.ask
                
                print(f"{symbol:<12} | {bid_price:<15} | {ask_price:<15}")
            
            print("==================================================")
            
            # Har 0.5 second baad update hoga taake live feeling aaye
            time.sleep(0.5) 

    except KeyboardInterrupt:
        print("\nLive data fetching rok di gayi hai.")
    
    finally:
        mt5.shutdown()

if __name__ == "__main__":
    fetch_live_prices()