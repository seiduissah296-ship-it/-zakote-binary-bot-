import os
import asyncio
import requests

from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes
)

TOKEN = os.getenv("TELEGRAM_TOKEN")
API_KEY = os.getenv("TWELVE_DATA_API_KEY")

def analyse_market(symbol):

    url = "https://api.twelvedata.com/time_series"

    params = {
        "symbol": symbol,
        "interval": "1h",
        "outputsize": 60,
        "apikey": API_KEY
    }

    response = requests.get(url, params=params, timeout=20)
    data = response.json()

    if "values" not in data:
        return "Market data unavailable. Check the currency pair or API limit."

    candles = data["values"]
    closes = [float(c["close"]) for c in reversed(candles)]
    highs = [float(c["high"]) for c in reversed(candles)]
    lows = [float(c["low"]) for c in reversed(candles)]

    price = closes[-1]

    ema20 = sum(closes[-20:]) / 20
    ema50 = sum(closes[-50:]) / 50

    if ema20 > ema50 and price > ema20:
        trend = "BULLISH"
    elif ema20 < ema50 and price < ema20:
        trend = "BEARISH"
    else:
        trend = "NEUTRAL"

    ranges = [
        highs[i] - lows[i]
        for i in range(1, len(closes))
    ]

    atr = sum(ranges[-14:]) / 14

    stop_distance = atr * 1.5
    target_distance = stop_distance * 2

    if trend == "BULLISH":
        stop = price - stop_distance
        target = price + target_distance

    elif trend == "BEARISH":
        stop = price + stop_distance
        target = price - target_distance

    else:
        stop = None
        target = None

    result = (
        f"📊 ZAKOTE FOREX ANALYSIS\n\n"
        f"Pair: {symbol}\n"
        f"Timeframe: 1 Hour\n"
        f"Current price: {price}\n"
        f"Market trend: {trend}\n"
        f"EMA 20: {ema20:.5f}\n"
        f"EMA 50: {ema50:.5f}\n"
    )

    if stop is not None:
        result += (
            f"\n📍 Reference entry: {price}\n"
            f"🛑 Illustrative SL: {stop:.5f}\n"
            f"🎯 Illustrative TP: {target:.5f}\n"
            f"Risk/Reward: 1:2\n"
        )
    else:
        result += "\nNo clear trend. No example levels generated.\n"

    result += (
        "\n⚠️ Educational paper analysis only. "
        "Not a live trading instruction."
    )

    return result


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "WELCOME TO ZAKOTE FOREX BOT! 🚀\n\n"
        "Use /analyze EUR/USD to analyse a currency pair.\n\n"
        "Educational analysis only."
        async def analyze(update, context):
    message = (
        "📊 ZAKOTE MARKET EDUCATION\n\n"
        "Market analysis is for learning purposes.\n\n"
        "I can help explain:\n"
        "• Market trends\n"
        "• Moving averages\n"
        "• Price movements\n"
        "• Market volatility\n\n"
        "No real-money trading instructions are provided."
    )
    await update.message.reply_text(message)

    if not API_KEY:
        await update.message.reply_text("Market data API is not configured.")
        return

    symbol = context.args[0] if context.args else "EUR/USD"

    await update.message.reply_text("📊 Analysing market data...")

    try:
        result = await asyncio.to_thread(analyse_market, symbol)
        await update.message.reply_text(result)

    except Exception:
        await update.message.reply_text(
            "Analysis failed. Please try again later."
        )


def calculate_example(entry, exit_price, units):
    profit_loss = (exit_price - entry) * units

    return (
        f"Entry price: {entry}\n"
        f"Exit price: {exit_price}\n"
        f"Units: {units}\n"
        f"Hypothetical profit/loss: {profit_loss:.2f}"
    )
def main():

    if not TOKEN:
        raise ValueError("Telegram token is missing")

    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("analyze", analyze))

    print("ZAKOTE FOREX BOT IS RUNNING")

    app.run_polling()


if __name__ == "__main__":
    main()
