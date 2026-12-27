import os


def _as_bool(name: str, default: bool = False) -> bool:
    return os.getenv(name, str(default)).strip().lower() in {"1", "true", "yes", "on"}


POCKET_SSID = os.getenv("POCKET_SSID", "").strip()
POCKET_DEMO = _as_bool("POCKET_DEMO", True)
LIVE_TRADING = _as_bool("LIVE_TRADING", False)
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "").strip()
DEFAULT_PAIR = os.getenv("DEFAULT_PAIR", "EURUSD_otc").strip()
TRADE_AMOUNT = float(os.getenv("TRADE_AMOUNT", "1"))
TRADE_EXPIRATION = int(os.getenv("TRADE_EXPIRATION", "60"))
MIN_CONFIDENCE = float(os.getenv("MIN_CONFIDENCE", "70"))
COOLDOWN_SECONDS = int(os.getenv("COOLDOWN_SECONDS", "90"))
MAX_DAILY_LOSS = float(os.getenv("MAX_DAILY_LOSS", "20"))
