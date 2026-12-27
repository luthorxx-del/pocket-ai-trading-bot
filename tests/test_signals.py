from app.signals import analyze_candles


def bullish_candles():
    candles = []
    price = 1.100
    for i in range(80):
        price += 0.0001
        candles.append({
            "open": price - 0.00008,
            "high": price + 0.00015,
            "low": price - 0.00012,
            "close": price,
            "volume": 100 + i,
        })
    return candles


def test_analyze_returns_supported_action():
    result = analyze_candles(bullish_candles(), minimum_confidence=70)
    assert result.action in {"BUY", "SELL", "HOLD"}
    assert 0 <= result.confidence <= 100
    assert result.reasons
