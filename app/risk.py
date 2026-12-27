import time
from dataclasses import dataclass


@dataclass
class RiskState:
    stopped: bool = False
    last_trade_at: float = 0
    daily_loss: float = 0
    open_trades: int = 0


class RiskManager:
    def __init__(self, cooldown_seconds: int, max_daily_loss: float):
        self.cooldown_seconds = cooldown_seconds
        self.max_daily_loss = max_daily_loss
        self.state = RiskState()

    def stop(self):
        self.state.stopped = True

    def allow(self) -> tuple[bool, str]:
        if self.state.stopped:
            return False, "Trading is stopped"
        if self.state.daily_loss >= self.max_daily_loss:
            return False, "Daily-loss limit reached"
        if time.time() - self.state.last_trade_at < self.cooldown_seconds:
            return False, "Cooldown is active"
        if self.state.open_trades > 0:
            return False, "Another trade is still open"
        return True, "Risk checks passed"

    def record_trade(self):
        self.state.last_trade_at = time.time()
        self.state.open_trades += 1

    def record_close(self, profit: float):
        self.state.open_trades = max(0, self.state.open_trades - 1)
        if profit < 0:
            self.state.daily_loss += abs(profit)
