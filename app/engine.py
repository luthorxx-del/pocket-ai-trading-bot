import logging
import os
import time

from app.broker import PocketOptionBroker
from app.config import (
    LIVE_TRADING,
    MIN_CONFIDENCE,
    POCKET_DEMO,
    TRADE_EXPIRATION,
)
from app.risk import RiskManager
from app.signals import analyze_candles

logger = logging.getLogger("engine")


class TradingEngine:
    def __init__(self, telegram=None):
        self.broker = PocketOptionBroker(demo=POCKET_DEMO)
        self.risk = RiskManager(
            cooldown_seconds=int(os.getenv("COOLDOWN_SECONDS", "90")),
            max_daily_loss=float(os.getenv("MAX_DAILY_LOSS", "20")),
        )
        self.telegram = telegram
        self.last_scan = 0

    def connect(self) -> bool:
        if not POCKET_DEMO and not LIVE_TRADING:
            logger.info("Real-account broker mode is disabled by LIVE_TRADING")
        return self.broker.connect()

    def analyze(self, pair: str):
        candles = self.broker.get_history(pair)
        return analyze_candles(candles, minimum_confidence=MIN_CONFIDENCE)

    def status_text(self) -> str:
        return (
            f"Mode: {'LIVE' if LIVE_TRADING else 'PAPER'}\n"
            f"Account: {'demo' if POCKET_DEMO else 'real'}\n"
            f"Broker connected: {self.broker.connected}\n"
            f"Balance: {self.broker.get_balance()}\n"
            f"Stopped: {self.risk.state.stopped}\n"
            f"Open trades: {self.risk.state.open_trades}\n"
            f"Daily loss: {self.risk.state.daily_loss:.2f}"
        )

    def format_analysis(self, pair: str, result) -> str:
        reasons = "\n".join(f"- {reason}" for reason in result.reasons)
        return (
            f"{pair}\n"
            f"Signal: {result.action}\n"
            f"Confidence: {result.confidence:.1f}%\n"
            f"RSI: {result.rsi:.2f}\n"
            f"MACD: {result.macd:.6f}\n"
            f"Trend: {result.ema_trend}\n"
            f"Volume: {result.volume_score:.1f}\n"
            f"Market: {result.market_condition}\n"
            f"Sentiment: {result.sentiment}\n"
            f"{reasons}"
        )

    def place_trade(self, pair: str, amount: float, expiration: int):
        allowed, reason = self.risk.allow()
        if not allowed:
            return f"Trade blocked: {reason}"

        result = self.analyze(pair)
        if result.action not in {"BUY", "SELL"}:
            return f"No trade: {result.action} ({result.confidence:.1f}% confidence)"
        if result.confidence < MIN_CONFIDENCE:
            return f"Confidence {result.confidence:.1f}% is below the {MIN_CONFIDENCE:.1f}% limit"
        if not LIVE_TRADING:
            self.risk.record_trade()
            return (
                f"PAPER {result.action}: {pair}\n"
                f"Amount: {amount}\nExpiration: {expiration}s\n"
                f"Confidence: {result.confidence:.1f}%"
            )

        if not self.broker.connected:
            return "Trade blocked: broker is not connected"

        try:
            status, trade_id = self.broker.buy(amount, pair, result.action, expiration)
            if status:
                self.risk.record_trade()
                return f"LIVE {result.action}: {pair}\nTrade ID: {trade_id}\nConfidence: {result.confidence:.1f}%"
            return "Trade failed: PocketOption rejected the order"
        except Exception as exc:
            logger.exception("Trade placement failed")
            return f"Trade failed: {exc}"

    async def automated_scan(self, pair: str, amount: float):
        if time.time() - self.last_scan < 30:
            return
        self.last_scan = time.time()
        result = self.analyze(pair)
        if result.action in {"BUY", "SELL"} and LIVE_TRADING:
            message = self.place_trade(pair, amount, TRADE_EXPIRATION)
            if self.telegram:
                await self.telegram.send(message)
