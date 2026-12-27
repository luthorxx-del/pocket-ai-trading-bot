import asyncio
import logging

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

from app.config import (
    DEFAULT_PAIR,
    LIVE_TRADING,
    MIN_CONFIDENCE,
    POCKET_DEMO,
    TRADE_AMOUNT,
    TRADE_EXPIRATION,
)

logger = logging.getLogger("telegram")


class TelegramController:
    def __init__(self, token: str, chat_id: str, engine):
        self.token = token
        self.chat_id = chat_id
        self.engine = engine
        self.application = None

    async def send(self, text: str):
        if not self.application or not self.chat_id:
            return
        await self.application.bot.send_message(chat_id=self.chat_id, text=text)

    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "Pocket AI Trading Bot\n"
            "/status\n/analyze <pair>\n/trade <pair> <amount> <seconds>\n/stop"
        )

    async def status(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(self.engine.status_text())

    async def analyze(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        pair = context.args[0] if context.args else DEFAULT_PAIR
        result = await asyncio.to_thread(self.engine.analyze, pair)
        await update.message.reply_text(self.engine.format_analysis(pair, result))

    async def trade(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        pair = context.args[0] if context.args else DEFAULT_PAIR
        amount = float(context.args[1]) if len(context.args) > 1 else TRADE_AMOUNT
        expiration = int(context.args[2]) if len(context.args) > 2 else TRADE_EXPIRATION
        result = await asyncio.to_thread(self.engine.place_trade, pair, amount, expiration)
        await update.message.reply_text(result)

    async def stop(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        self.engine.risk.stop()
        await update.message.reply_text("New automated trades stopped.")

    def build_application(self):
        if not self.token:
            return None
        application = Application.builder().token(self.token).build()
        application.add_handler(CommandHandler("start", self.start))
        application.add_handler(CommandHandler("status", self.status))
        application.add_handler(CommandHandler("analyze", self.analyze))
        application.add_handler(CommandHandler("trade", self.trade))
        application.add_handler(CommandHandler("stop", self.stop))
        self.application = application
        return application
