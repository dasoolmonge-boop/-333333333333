import os
import json
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.types import (
    InlineKeyboardMarkup, InlineKeyboardButton,
    WebAppInfo, MenuButtonWebApp
)
from aiogram.filters import CommandStart
from aiogram.enums import ParseMode
import asyncio

# ===== CONFIG =====
BOT_TOKEN = os.getenv("BOT_TOKEN", "8772760363:AAEJzb-RqoMeQHkaEjoaSP61-Wqv5vPeby0")
ADMIN_ID = int(os.getenv("ADMIN_ID", "1066867845"))
WEBAPP_URL = os.getenv("WEBAPP_URL", "https://khaan-dyt.bothost.tech")

# ===== SETUP =====
logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN, default=types.DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()


# ===== /start =====
@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    """Send welcome message with WebApp button"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="🏨 Открыть сайт Чалама",
            web_app=WebAppInfo(url=WEBAPP_URL)
        )],
        [InlineKeyboardButton(
            text="📞 Позвонить",
            url="tel:+73942221082"
        )],
    ])

    await message.answer(
        "🏨 <b>Добро пожаловать в ООО «Чалама»!</b>\n\n"
        "Мы объединяем лучшие места для отдыха в Республике Тыва:\n\n"
        "🏨 <b>Отель «Чалама»</b> — комфортные номера в центре Кызыла\n"
        "⛺ <b>Юрточный отель «Хаан-Дыт»</b> — загородный отдых на природе\n"
        "🍽 <b>Ресторан «Чалама»</b> — лучшая кухня Тувы\n"
        "🍸 <b>Бар «Скала»</b> — атмосферное место с живой музыкой\n\n"
        "Нажмите кнопку ниже, чтобы забронировать номер или юрту:",
        reply_markup=keyboard
    )


# ===== Handle WebApp data =====
@dp.message(F.web_app_data)
async def handle_webapp_data(message: types.Message):
    """Process booking data sent from WebApp"""
    try:
        data = json.loads(message.web_app_data.data)

        type_label = "🏨 Отель «Чалама»" if data.get("type") == "hotel" else "⛺ Юрты «Хаан-Дыт»"

        # Format message for admin
        admin_text = (
            f"📌 <b>Новая бронь через Mini App!</b>\n\n"
            f"{type_label}\n"
            f"🛏 <b>{data.get('room', '—')}</b>\n"
            f"📅 {data.get('checkIn', '—')} — {data.get('checkOut', '—')} ({data.get('nights', '?')} ноч.)\n"
            f"👤 {data.get('guest', '—')}\n"
            f"📞 {data.get('phone', '—')}\n"
        )
        if data.get("addons"):
            admin_text += f"➕ {', '.join(data['addons'])}\n"
        admin_text += f"\n💰 <b>Итого: {data.get('total', '—')} ₽</b>"
        admin_text += f"\n\n🔖 ID: <code>{data.get('id', '—')}</code>"
        admin_text += f"\n👤 Telegram: @{message.from_user.username or '—'} (ID: {message.from_user.id})"

        # Send to admin
        try:
            await bot.send_message(ADMIN_ID, admin_text)
        except Exception as e:
            logging.error(f"Failed to send to admin: {e}")

        # Confirm to user
        await message.answer(
            "✅ <b>Ваша бронь принята!</b>\n\n"
            f"{type_label}\n"
            f"🛏 {data.get('room', '—')}\n"
            f"📅 {data.get('checkIn', '—')} — {data.get('checkOut', '—')}\n"
            f"💰 <b>Итого: {data.get('total', '—')} ₽</b>\n\n"
            "Наш менеджер свяжется с вами в течение 15 минут для подтверждения. "
            "Спасибо, что выбрали «Чалама»! 🙏"
        )

    except json.JSONDecodeError:
        await message.answer("❌ Ошибка обработки данных бронирования.")
    except Exception as e:
        logging.error(f"Error handling webapp data: {e}")
        await message.answer("❌ Произошла ошибка. Попробуйте позже.")


# ===== /help =====
@dp.message(F.text == "/help")
async def cmd_help(message: types.Message):
    await message.answer(
        "ℹ️ <b>Помощь</b>\n\n"
        "/start — Открыть меню бронирования\n"
        "/help — Показать эту справку\n\n"
        "📞 Телефон: +7 (394) 222-10-82\n"
        "📧 Email: info@chalamahotel.ru\n"
        "📍 г. Кызыл, ул. Интернациональная, 12"
    )


# ===== /admin — admin info =====
@dp.message(F.text == "/admin")
async def cmd_admin(message: types.Message):
    if message.from_user.id == ADMIN_ID:
        await message.answer(
            "⚙️ <b>Панель администратора</b>\n\n"
            f"🤖 Бот активен\n"
            f"🌐 WebApp: {WEBAPP_URL}\n"
            f"👤 Admin ID: {ADMIN_ID}\n\n"
            "Все новые брони будут приходить сюда."
        )
    else:
        await message.answer("❌ У вас нет доступа к этой команде.")


# ===== SET MENU BUTTON =====
async def set_menu_button():
    """Set the WebApp as the bot's menu button"""
    try:
        await bot.set_chat_menu_button(
            menu_button=MenuButtonWebApp(
                text="🏨 Бронирование",
                web_app=WebAppInfo(url=WEBAPP_URL)
            )
        )
        logging.info("Menu button set successfully")
    except Exception as e:
        logging.error(f"Failed to set menu button: {e}")


# ===== MAIN =====
async def main():
    await set_menu_button()
    logging.info("Bot started!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
