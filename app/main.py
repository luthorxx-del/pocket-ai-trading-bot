import asyncio
import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import (
    DEFAULT_PAIR,
    TELEGRAM_BOT_TOKEN,
    TELEGRAM_CHAT_ID,
    TRADE_AMOUNT,
)
from app.engine import TradingEngine
from app.telegram_bot import TelegramController

logging.basicConfig(level=logging.INFO)
engine = None
telegram = None


async def scan_loop():
    while True:
        if engine:
            await engine.automated_scan(DEFAULT_PAIR, TRADE_AMOUNT)
        await asyncio.sleep(30)


@asynccontextmanager
async def lifespan(app: FastAPI):
    global engine, telegram
    engine = TradingEngine()
    engine.connect()
    telegram = TelegramController(TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, engine) if TELEGRAM_BOT_TOKEN else None
    engine.telegram = telegram
    application = telegram.build_application() if telegram else None

    tasks = []
    if application:
        await application.initialize()
        await application.start()
        await application.updater.start_polling(drop_pending_updates=True)
        tasks.append(asyncio.create_task(scan_loop()))
    else:
        tasks.append(asyncio.create_task(scan_loop()))

    yield

    for task in tasks:
        task.cancel()
    if application:
        await application.updater.stop()
        await application.stop()
        await application.shutdown()


app = FastAPI(title="Pocket AI Trading Bot", lifespan=lifespan)


@app.get("/")
async def root():
    return {"status": "ok", "service": "pocket-ai-trading-bot"}


@app.get("/health")
async def health():
    return {"status": "healthy", "engine": engine is not None}


@app.get("/status")
async def status():
    if engine is None:
        return {"status": "starting"}
    return {"status": "ok", "text": engine.status_text()}
