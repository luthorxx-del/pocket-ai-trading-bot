# Pocket AI Trading Bot

An original Telegram and Render-hosted trading assistant for PocketOption.

It provides:

- 60-second candle analysis
- RSI, MACD, moving-average, support/resistance, momentum, and volume features
- BUY / SELL / HOLD recommendations
- Telegram commands and status alerts
- Live or demo PocketOption execution through an unofficial Python adapter
- Paper-trading mode
- Trade cooldowns and daily-loss limits
- Render deployment configuration

> Trading involves substantial risk. This software is educational and is not a guarantee of profit. The PocketOption integration is unofficial and depends on a third-party adapter.

## Strategy

The bot converts OHLCV history into an ensemble feature score:

- RSI and MACD direction
- Fast/slow EMA trend
- Price position relative to moving averages
- Bullish or bearish candle momentum
- Volume strength
- Support/resistance proximity

The strategy only returns BUY or SELL when every decision gate passes:

- Minimum confidence
- Minimum volume score
- Cooldown elapsed
- Daily-loss cap not reached
- Maximum open trades not exceeded
- Valid market, balance, and payout data

## Telegram commands

| Command | Description |
| --- | --- |
| `/start` | Show bot status and available commands |
| `/status` | Show configuration, balance, and risk limits |
| `/analyze EURUSD_otc` | Analyze a pair without placing a trade |
| `/trade EURUSD_otc 1 60` | Place a trade: pair, amount, expiration seconds |
| `/stop` | Stop new automated trades |

## Local setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Set `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` for Telegram.

## Environment variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `POCKET_SSID` | empty | Full PocketOption authentication session string |
| `POCKET_DEMO` | `true` | Use the demo account |
| `LIVE_TRADING` | `false` | Permit live trade placement |
| `TELEGRAM_BOT_TOKEN` | empty | Telegram bot token |
| `TELEGRAM_CHAT_ID` | empty | Telegram alert chat |
| `DEFAULT_PAIR` | `EURUSD_otc` | Pair analyzed by the scheduler |
| `TRADE_AMOUNT` | `1` | Default amount |
| `TRADE_EXPIRATION` | `60` | Expiration in seconds |
| `MIN_CONFIDENCE` | `70` | Minimum BUY/SELL confidence |
| `COOLDOWN_SECONDS` | `90` | Minimum time between trades |
| `MAX_DAILY_LOSS` | `20` | Maximum recorded loss before stop |

Never commit `POCKET_SSID`, Telegram tokens, or `.env`.

## Live PocketOption configuration

The live adapter uses `PocketOption(demo=False, ssid=POCKET_SSID)` and the unofficial `pocketoptionapi` package. `POCKET_SSID` must contain the full authentication session string produced by PocketOption. Rotate it after use or suspected exposure.

Before enabling live trading:

1. Start with `POCKET_DEMO=true` and `LIVE_TRADING=false`.
2. Confirm `/status` and `/analyze` return valid data.
3. Set `LIVE_TRADING=true` only after verifying the adapter, pair name, account, and risk limits.
4. Use the PocketOption demo account first.

## Render

Use the included `render.yaml`:

- Web service runs FastAPI and Telegram polling
- Set environment variables in the Render dashboard
- Use a persistent disk if you want trade history to survive restarts

Telegram polling is suitable for a single Render process. For multiple replicas, use a Telegram webhook or an external worker instead.
