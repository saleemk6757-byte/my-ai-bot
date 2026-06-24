import MetaTrader5 as mt5
import sys

def place_market_order(symbol, order_type, lot_size, sl_distance=2.0, tp_distance=4.0):
    """
    symbol: "XAUUSD" ya "XAGUSD"
    order_type: "BUY" ya "SELL"
    lot_size: e.g., 0.01, 0.1
    sl_distance: Current price se kitne dollar door SL rakhna hai (e.g., Gold k liye $2 door)
    tp_distance: Current price se kitne dollar door TP rakhna hai (e.g., Gold k liye $4 door)
    """
    if not mt5.initialize():
        print("MT5 Initialize nahi ho saka.")
        return False

    # 1. Live price uthana taake SL/TP calculate ho sake
    tick = mt5.symbol_info_tick(symbol)
    if tick is None:
        print(f"Symbol {symbol} ka data nahi mila.")
        mt5.shutdown()
        return False

    # 2. Order parameters set karna based on Buy/Sell
    if order_type.upper() == "BUY":
        type_mt5 = mt5.ORDER_TYPE_BUY
        price = tick.ask
        sl = price - sl_distance  # Buy mein SL neechay hota hai
        tp = price + tp_distance  # Buy mein TP upar hota hai
    elif order_type.upper() == "SELL":
        type_mt5 = mt5.ORDER_TYPE_SELL
        price = tick.bid
        sl = price + sl_distance  # Sell mein SL upar hota hai
        tp = price - tp_distance  # Sell mein TP neechay hota hai
    else:
        print("Ghalat order type! Sirf 'BUY' ya 'SELL' chalega.")
        return False

    # 3. Request struct banana jo MT5 ko bheji jayegi
    request = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": symbol,
        "volume": lot_size,
        "type": type_mt5,
        "price": price,
        "sl": sl,
        "tp": tp,
        "deviation": 20,  # Price slip buffer
        "magic": 202606,  # Is bot ka unique ID code
        "comment": "AI Bot Test Trade",
        "type_time": mt5.ORDER_TIME_GTC,
        "type_filling": mt5.ORDER_FILLING_IOC, # standard filling
    }

    # 4. Order send karna
    print(f"Sending {order_type} order for {symbol} with Lot: {lot_size}...")
    result = mt5.order_send(request)

    # 5. Result check karna
    if result.retcode != mt5.TRADE_RETCODE_DONE:
        print(f"❌ Order fail ho gaya! Error code: {result.retcode}")
        print(f"Error detail: {result.comment}")
        mt5.shutdown()
        return False
    
    print(f"✓ Order successfully lag gaya! Ticket ID: {result.order}")
    mt5.shutdown()
    return True

if __name__ == "__main__":
    # CHALANAY SE PEHLE: Check karein k MT5 mein 'Algo Trading' ka button upar ON (Green) ho!
    # Test: Gold (XAUUSD) par 0.01 lot ki BUY trade lagayein
    place_market_order(symbol="XAUUSD", order_type="BUY", lot_size=0.01)