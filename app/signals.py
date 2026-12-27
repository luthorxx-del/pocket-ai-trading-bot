from dataclasses import asdict, dataclass

import pandas as pd


@dataclass
class Analysis:
    action: str
    confidence: float
    rsi: float
    macd: float
    macd_signal: float
    ema_trend: str
    volume_score: float
    support: float
    resistance: float
    market_condition: str
    sentiment: str
    reasons: list[str]

    def to_dict(self) -> dict:
        return asdict(self)


def analyze_candles(candles: list[dict], minimum_confidence: float = 70) -> Analysis:
    if len(candles) < 30:
        return Analysis(
            "HOLD", 0, 50, 0, 0, "insufficient data", 0, 0, 0,
            "insufficient data", "neutral", ["At least 30 candles are required"],
        )

    frame = pd.DataFrame(candles)
    close = frame["close"].astype(float)
    high = frame["high"].astype(float)
    low = frame["low"].astype(float)
    volume = frame["volume"].astype(float) if "volume" in frame else pd.Series(1.0, index=frame.index)

    delta = close.diff()
    gains = delta.where(delta > 0, 0).rolling(14).mean()
    losses = (-delta.where(delta < 0, 0)).rolling(14).mean()
    rs = gains / losses.replace(0, 1e-9)
    rsi = float((100 - (100 / (1 + rs))).iloc[-1])

    ema_fast = close.ewm(span=12, adjust=False).mean()
    ema_slow = close.ewm(span=26, adjust=False).mean()
    macd = ema_fast - ema_slow
    macd_signal = macd.ewm(span=9, adjust=False).mean()
    macd_value = float(macd.iloc[-1])
    macd_signal_value = float(macd_signal.iloc[-1])

    fast = float(ema_fast.iloc[-1])
    slow = float(ema_slow.iloc[-1])
    ema_trend = "bullish" if fast > slow else "bearish"

    recent_volume = volume.tail(20)
    volume_score = float(min(100, (recent_volume.iloc[-1] / recent_volume.mean()) * 100)) if recent_volume.mean() else 0

    support = float(low.tail(20).min())
    resistance = float(high.tail(20).max())
    last = float(close.iloc[-1])
    body = float(close.iloc[-1] - frame["open"].astype(float).iloc[-1])

    bullish = sum([
        rsi < 70,
        macd_value > macd_signal_value,
        fast > slow,
        body > 0,
        last < resistance,
    ])
    bearish = sum([
        rsi > 30,
        macd_value < macd_signal_value,
        fast < slow,
        body < 0,
        last > support,
    ])

    bullish_score = max(0, min(100, 50 + bullish * 10))
    bearish_score = max(0, min(100, 50 + bearish * 10))

    if bullish_score >= minimum_confidence and bullish_score > bearish_score:
        action = "BUY"
        confidence = bullish_score
        sentiment = "bullish"
    elif bearish_score >= minimum_confidence and bearish_score > bullish_score:
        action = "SELL"
        confidence = bearish_score
        sentiment = "bearish"
    else:
        action = "HOLD"
        confidence = max(bullish_score, bearish_score)
        sentiment = "neutral"

    market_condition = "optimal" if volume_score >= 70 and confidence >= minimum_confidence else "mixed"
    reasons = []
    if rsi < 30:
        reasons.append("RSI is oversold")
    elif rsi > 70:
        reasons.append("RSI is overbought")
    else:
        reasons.append(f"RSI is neutral at {rsi:.1f}")
    reasons.append(f"MACD is {'bullish' if macd_value > macd_signal_value else 'bearish'}")
    reasons.append(f"Moving average trend is {ema_trend}")
    reasons.append(f"Volume score is {volume_score:.1f}")

    return Analysis(
        action=action,
        confidence=round(confidence, 2),
        rsi=round(rsi, 2),
        macd=round(macd_value, 8),
        macd_signal=round(macd_signal_value, 8),
        ema_trend=ema_trend,
        volume_score=round(volume_score, 2),
        support=round(support, 8),
        resistance=round(resistance, 8),
        market_condition=market_condition,
        sentiment=sentiment,
        reasons=reasons,
    )
