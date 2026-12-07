import os
import datetime
import requests

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

def get_market_movers():
    now_sl = datetime.datetime.utcnow() + datetime.timedelta(hours=5, minutes=30)
    lines = [
        "📡 *SCYLA AI — CSE Daily Swing Scanner*",
        f"🕒 _{now_sl.strftime('%Y-%m-%d %I:%M %p')} SL Time_\n",
    ]

    try:
        res = requests.post("https://www.cse.lk/api/tradeSummary", timeout=20).json()
        stocks = res.get("reqTradeSummery", [])

        # Filter liquid stocks with decent volume and valid price
        liquid = [
            s for s in stocks
            if float(s.get("price") or 0) >= 5.0
            and int(s.get("sharevolume") or 0) >= 50000
        ]

        # Best to BUY: Strong positive momentum (+2% to +9%) with high volume (breakout candidates)
        buy_candidates = sorted(
            [s for s in liquid if 2.0 <= float(s.get("percentageChange") or 0) <= 9.0],
            key=lambda x: (float(x.get("percentageChange") or 0), int(x.get("sharevolume") or 0)),
            reverse=True
        )[:3]

        # Best to SELL: Overextended spikes (> +9%) OR sharp breakdowns (< -3.5%)
        sell_candidates = sorted(
            [
                s for s in liquid
                if float(s.get("percentageChange") or 0) > 9.0
                or float(s.get("percentageChange") or 0) <= -3.5
            ],
            key=lambda x: abs(float(x.get("percentageChange") or 0)),
            reverse=True
        )[:3]

        lines.append("🟢 *BEST TO BUY TODAY (Swing Breakout Candidates):*")
        if buy_candidates:
            for s in buy_candidates:
                sym = s.get("symbol", "")
                name = s.get("name", sym)
                price = float(s.get("price") or 0)
                pct = float(s.get("percentageChange") or 0)
                vol = int(s.get("sharevolume") or 0)
                sl = round(price * 0.95, 2)
                tp = round(price * 1.10, 2)
                lines.append(
                    f"• *{name}* (`{sym}`): LKR {price:.2f} (`{pct:+.2f}%`)\n"
                    f"  Vol: {vol:,} | SL: {sl} | Target: {tp}"
                )
        else:
            lines.append("• Ada clear breakout volume buy setup ekak na.")

        lines.append("\n🔴 *BEST TO SELL / EXIT TODAY (Take Profit / Breakdown):*")
        if sell_candidates:
            for s in sell_candidates:
                sym = s.get("symbol", "")
                name = s.get("name", sym)
                price = float(s.get("price") or 0)
                pct = float(s.get("percentageChange") or 0)
                reason = "Overextended spike — book profit" if pct > 0 else "Heavy selling breakdown"
                lines.append(
                    f"• *{name}* (`{sym}`): LKR {price:.2f} (`{pct:+.2f}%`)\n"
                    f"  _{reason}_"
                )
        else:
            lines.append("• Ada extreme overbought/breakdown sell alert ekak na.")

    except Exception as e:
        lines.append(f"⚠️ CSE Market data fetch error: {e}")

    lines.append("\n🎬 *YouTube Pipeline:* Daily 9:16 Short hook & prompt ready.")
    return "\n".join(lines)

def send_telegram(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    requests.post(url, json={"chat_id": CHAT_ID, "text": text, "parse_mode": "Markdown"}, timeout=20)

if __name__ == "__main__":
    send_telegram(get_market_movers())
              
