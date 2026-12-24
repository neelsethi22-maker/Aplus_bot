import requests, time, os

TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID = "8387100839"

def send(msg):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    try:
        requests.post(url, data={"chat_id": CHAT_ID, "text": msg}, timeout=10)
    except: pass

def get_rsi(prices, period=14):
    gains=[]; losses=[]
    for i in range(1, len(prices)):
        d = prices[i]-prices[i-1]
        gains.append(max(d,0)); losses.append(max(-d,0))
    if len(gains)<period: return 50,50
    avg_g=sum(gains[-period:])/period
    avg_l=sum(losses[-period:])/period
    if avg_l==0: return 100,100
    rs=avg_g/avg_l
    rsi=100-(100/(1+rs))
    # prev rsi
    avg_g2=sum(gains[-period-1:-1])/period
    avg_l2=sum(losses[-period-1:-1])/period
    rs2=avg_g2/avg_l2 if avg_l2!=0 else 100
    rsi2=100-(100/(1+rs2))
    return rsi, rsi2

def get_top50():
    data=requests.get("https://api.binance.com/api/v3/ticker/24hr", timeout=15).json()
    usdt=[x for x in data if x['symbol'].endswith('USDT')]
    usdt=sorted(usdt, key=lambda x: float(x['quoteVolume']), reverse=True)
    return [x['symbol'] for x in usdt[:50]]

def check(coin):
    data=requests.get(f"https://api.binance.com/api/v3/klines?symbol={coin}&interval=1h&limit=100", timeout=15).json()
    prices=[float(x[4]) for x in data]
    if len(prices)<60: return
    rsi, prev_rsi = get_rsi(prices)
    price=prices[-1]; prev_price=prices[-2]
    ema50=sum(prices[-50:])/50
    if price < ema50: return
    if prev_rsi < 55 and rsi >= 55:
        send(f"V1 SIGNAL - {coin} - UPTREND + RSI 55 Cross - Price {price}")
    if 25 <= rsi <= 40 and price < prev_price and rsi > prev_rsi:
        send(f"HIDDEN BULLISH / PRICE ACTION - {coin} - RSI {round(rsi,1)} - Price {price}")
    if price > prev_price * 1.01:
        send(f"ICT SIGNAL - {coin} - 1% Pump - Price {price}")
    if abs(price-prev_price)/prev_price > 0.005:
        send(f"OC GAP - {coin} - Gap - Price {price}")

coins=get_top50()
for c in coins:
    try: check(c)
    except: pass
    time.sleep(0.5)
print("Done")
