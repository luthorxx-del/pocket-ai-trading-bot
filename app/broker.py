import asyncio
import logging
import time

from app.config import POCKET_DEMO, POCKET_SSID

logger = logging.getLogger("trading")


class PocketOptionBroker:
    def __init__(self, demo: bool = POCKET_DEMO, ssid: str = POCKET_SSID):
        self.demo = demo
        self.ssid = ssid
        self.api = None
        self.connected = False

    def connect(self) -> bool:
        if not self.ssid:
            logger.warning("POCKET_SSID is not configured")
            return False

        try:
            from pocketoptionapi.stable_api import PocketOption

            self.api = PocketOption(demo=self.demo, ssid=self.ssid)
            self.api.connect()

            deadline = time.time() + 20
            while time.time() < deadline:
                if self.api.check_connect():
                    self.connected = True
                    return True
                time.sleep(0.25)
        except Exception as exc:
            logger.exception("PocketOption connection failed: %s", exc)
        return False

    def get_balance(self):
        if not self.connected or self.api is None:
            return None
        return self.api.GetBalance()

    def get_history(self, pair: str) -> list[dict]:
        if not self.connected or self.api is None:
            return []

        self.api.ChangeSymbol(pair, 60)
        time.sleep(1)
        history = self.api.GetHistory(pair)
        if not history:
            return []

        candles = []
        for row in history:
            if isinstance(row, dict):
                candles.append({
                    "open": row.get("open", 0),
                    "high": row.get("high", 0),
                    "low": row.get("low", 0),
                    "close": row.get("close", 0),
                    "volume": row.get("volume", 1),
                })
            elif isinstance(row, (list, tuple)) and len(row) >= 5:
                candles.append({
                    "open": row[1],
                    "high": row[2],
                    "low": row[3],
                    "close": row[4],
                    "volume": row[5] if len(row) > 5 else 1,
                })
        return candles

    def buy(self, amount: float, pair: str, action: str, expiration: int):
        if not self.connected or self.api is None:
            raise RuntimeError("PocketOption is not connected")
        return self.api.Buy(amount, pair, action.lower(), expiration)

    def check_win(self, trade_id):
        if not self.connected or self.api is None:
            raise RuntimeError("PocketOption is not connected")
        return self.api.CheckWin(trade_id)
