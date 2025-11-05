import logging
import json
import random
import time
from collections import Counter

# Импорты из библиотеки python-telegram-bot
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)
from telegram.constants import ParseMode

# --- НАСТРОЙКИ БОТА ---

# ⚠️ ВСТАВЬ СЮДА СВОЙ ТОКЕН, ПОЛУЧЕННЫЙ ОТ @BotFather
TOKEN = "7679286258:AAFMVGKv3mqdvDFqHINQHylhXGiwIYwOvn4" 

# Список мониторов с редкостями и ценами
MONITORS = {
    # Обычные (500 - 1500 МОчек)
    "ЭЛТ 'Вектор-86'": {"price": 500, "rarity": "обычный"},
    "Офисный BenQ GL2460": {"price": 650, "rarity": "обычный"},
    "Безымянный TN-монитор": {"price": 550, "rarity": "обычный"},
    "HP EliteDisplay E233": {"price": 750, "rarity": "обычный"},
    "Домашний Acer SA220Q": {"price": 600, "rarity": "обычный"},
    "Dell E1916H": {"price": 700, "rarity": "обычный"},
    "Samsung S24D330": {"price": 800, "rarity": "обычный"},
    "LG 22MK400H": {"price": 780, "rarity": "обычный"},
    "Philips 243V7Q": {"price": 720, "rarity": "обычный"},
    "AOC 22B2H": {"price": 680, "rarity": "обычный"},
    "ViewSonic VA2256": {"price": 810, "rarity": "обычный"},
    "IIYAMA G-MASTER": {"price": 900, "rarity": "обычный"},
    "Acer Nitro VG0": {"price": 1100, "rarity": "обычный"},
    "ASUS TUF Gaming": {"price": 1200, "rarity": "обычный"},
    "MSI Optix G241": {"price": 1300, "rarity": "обычный"},
    "Lenovo G27-20": {"price": 1250, "rarity": "обычный"},
    "HYPERX Armada": {"price": 1500, "rarity": "обычный"},
    "Gigabyte G24F": {"price": 1400, "rarity": "обычный"},
    "AOPEN 24HC1Q": {"price": 950, "rarity": "обычный"},
    "HUAWEI MateView": {"price": 1450, "rarity": "обычный"},
    "Xiaomi Mi Desktop": {"price": 1350, "rarity": "обычный"},
    "Dell UltraSharp U2422H": {"price": 1420, "rarity": "обычный"},
    "Samsung Odyssey G3": {"price": 1280, "rarity": "обычный"},
    "LG UltraGear 24GN600": {"price": 1380, "rarity": "обычный"},
    "ASUS ProArt PA278QV": {"price": 1490, "rarity": "обычный"},
    
    # Редкие (1600 - 5000 МОчек)
    "ЭЛТ Sony Trinitron": {"price": 1600, "rarity": "редкий"},
    "Изогнутый Samsung CRG9": {"price": 2200, "rarity": "редкий"},
    "Игровой Acer Predator X38": {"price": 3500, "rarity": "редкий"},
    "Профессиональный EIZO ColorEdge": {"price": 5000, "rarity": "редкий"},
    "LG UltraWide 38WN95C": {"price": 3200, "rarity": "редкий"},
    "Монитор с подсветкой Govee": {"price": 1800, "rarity": "редкий"},
    "ASUS ROG Swift PG329Q": {"price": 3800, "rarity": "редкий"},
    "Dell Alienware AW3423DW": {"price": 4500, "rarity": "редкий"},
    "Портативный Asus ZenScreen": {"price": 1650, "rarity": "редкий"},
    "Монитор с деревянной отделкой": {"price": 1900, "rarity": "редкий"},
    "Samsung The Frame": {"price": 2800, "rarity": "редкий"},
    "LG DualUp": {"price": 2600, "rarity": "редкий"},
    "MSI MPG ARTYMIS": {"price": 3400, "rarity": "редкий"},
    "AOC Agon Pro AG274QG": {"price": 3900, "rarity": "редкий"},
    "Gigabyte M32U": {"price": 3100, "rarity": "редкий"},
    "ViewSonic Elite XG270QG": {"price": 3700, "rarity": "редкий"},
    "Corsair Xeneon 32QHD165": {"price": 3600, "rarity": "редкий"},
    "Acer ConceptD CP3": {"price": 4200, "rarity": "редкий"},
    "HP Z38c": {"price": 2900, "rarity": "редкий"},
    "BenQ EX3203R": {"price": 2400, "rarity": "редкий"},
    "Philips Evnia 8000": {"price": 3300, "rarity": "редкий"},
    "Lenovo Legion Y44w": {"price": 4100, "rarity": "редкий"},
    "ASUSTek PA32UCG": {"price": 4800, "rarity": "редкий"},
    "Apple Studio Display": {"price": 4700, "rarity": "редкий"},
    "MSI Prestige PS341WU": {"price": 4400, "rarity": "редкий"},
    
    # Эпические (5100 - 15000 МОчек)
    "Samsung Odyssey Ark": {"price": 8000, "rarity": "эпический"},
    "LG UltraGear 45GR95QE": {"price": 7500, "rarity": "эпический"},
    "ASUS ROG Swift PG42UQ": {"price": 7000, "rarity": "эпический"},
    "Монитор с золотым покрытием": {"price": 12000, "rarity": "эпический"},
    "EIZO DuraVision FDH3601": {"price": 15000, "rarity": "эпический"},
    "Dell UP3218K": {"price": 14000, "rarity": "эпический"},
    "Acer Predator Z57": {"price": 9500, "rarity": "эпический"},
    "Прототип с гибким экраном": {"price": 11000, "rarity": "эпический"},
    "MSI MEG 342C QD-OLED": {"price": 7200, "rarity": "эпический"},
    "Samsung ViewFinity S9": {"price": 6800, "rarity": "эпический"},
    "LG 32EP950": {"price": 8500, "rarity": "эпический"},
    "ASUS ProArt PA32UCX": {"price": 12500, "rarity": "эпический"},
    "Corsair Xeneon Flex": {"price": 9000, "rarity": "эпический"},
    "AOC PD32M": {"price": 7800, "rarity": "эпический"},
    "Gigabyte AORUS FO48U": {"price": 8200, "rarity": "эпический"},
    "ViewSonic XG321UG": {"price": 8800, "rarity": "эпический"},
    "BenQ PD3220U": {"price": 6500, "rarity": "эпический"},
    "Philips Momentum 559M1RYV": {"price": 9200, "rarity": "эпический"},
    "Lenovo ThinkVision P40w": {"price": 7400, "rarity": "эпический"},
    "HP DreamColor Z32x": {"price": 7100, "rarity": "эпический"},
    "AOPEN PVO 32 Curved": {"price": 6000, "rarity": "эпический"},
    "IIYAMA G-MASTER GB3467WQSU": {"price": 5800, "rarity": "эпический"},
    "HYPERX Armada 27": {"price": 6300, "rarity": "эпический"},
    "Xiaomi Mi Curved Gaming": {"price": 5900, "rarity": "эпический"},
    "HUAWEI Vision S55": {"price": 6700, "rarity": "эпический"},
    
    # Легендарные (16000 - 100000 МОчек)
    "Samsung Odyssey Neo G9": {"price": 25000, "rarity": "легендарный"},
    "LG OLED Flex": {"price": 35000, "rarity": "легендарный"},
    "ASUS ROG Swift PG32UQX": {"price": 28000, "rarity": "легендарный"},
    "Монитор из обсидиана": {"price": 50000, "rarity": "легендарный"},
    "Dell UltraSharp UP3221QA": {"price": 32000, "rarity": "легендарный"},
    "Apple Pro Display XDR": {"price": 45000, "rarity": "легендарный"},
    "EIZO FDH3601": {"price": 60000, "rarity": "легендарный"},
    "Acer Predator X28": {"price": 22000, "rarity": "легендарный"},
    "Прототип с голографическим дисплеем": {"price": 88000, "rarity": "легендарный"},
    "MSI MEG 271Q": {"price": 26000, "rarity": "легендарный"},
    "Samsung S95C": {"price": 38000, "rarity": "легендарный"},
    "LG 48GQ900": {"price": 30000, "rarity": "легендарный"},
    "ASUS TUF Gaming VG289Q": {"price": 19000, "rarity": "легендарный"},
    "Corsair Xeneon 27QHD240": {"price": 27000, "rarity": "легендарный"},
    "AOC AGON PRO AG274UXP": {"price": 33000, "rarity": "легендарный"},
    "Gigabyte M28U": {"price": 24000, "rarity": "легендарный"},
    "ViewSonic ELITE XG271QG": {"price": 29000, "rarity": "легендарный"},
    "BenQ EX3203R": {"price": 21000, "rarity": "легендарный"},
    "Philips Evnia 8000": {"price": 31000, "rarity": "легендарный"},
    "Lenovo Legion Y27-30": {"price": 20000, "rarity": "легендарный"},
    "ASUSTek PA329CV": {"price": 34000, "rarity": "легендарный"},
    "HP Omen 27c": {"price": 23000, "rarity": "легендарный"},
    "Xiaomi Mi TV P1": {"price": 18000, "rarity": "легендарный"},
    "HUAWEI MateView GT": {"price": 25000, "rarity": "легендарный"},
    "Легендарный ЭЛТ IBM": {"price": 100000, "rarity": "легендарный"},
}

# Эмодзи для редкостей
RARITY_EMOJIS = {
    "обычный": "⚪",
    "редкий": "🔵", 
    "эпический": "🟣",
    "легендарный": "🟠"
}

# Перезарядка (кулдаун) для команды /mkart в секундах
COOLDOWN_SECONDS = 60  # 1 минута

# Имя файла для хранения данных пользователей
DATA_FILE = "user_data.json"

# --- КОНЕЦ НАСТРОЕК ---

# Настройка логирования (полезно для отладки)
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

# --- ФУНКЦИИ ДЛЯ РАБОТЫ С ДАННЫМИ ---

def load_data():
    """Загружает данные пользователей из JSON-файла."""
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            # Убедимся, что все user_id - строки
            return {str(k): v for k, v in data.items()}
    except (FileNotFoundError, json.JSONDecodeError):
        # Если файл не найден или пуст, возвращаем пустой словарь
        return {}

def save_data(data):
    """Сохраняет данные пользователей в JSON-файл."""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

# Загружаем данные при старте бота
user_data = load_data()

def get_user(user_id):
    """Получает или создает данные пользователя в 'user_data'."""
    user_id_str = str(user_id)  # JSON-ключи всегда строки
    if user_id_str not in user_data:
        # Создаем нового пользователя
        user_data[user_id_str] = {
            "balance": 0,
            "inventory": [],
            "last_kart_time": 0,
        }
    return user_data[user_id_str]

# --- ОБРАБОТЧИКИ КОМАНД ---

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Отправляет приветственное сообщение при /start."""
    user = update.effective_user
    await update.message.reply_html(
        f"Привет, {user.first_name}!\n\n"
        "Я бот для коллекционирования мониторов. Вот что я умею:\n\n"
        "🔹 `/mkart` (или `мкарточка`) - Получить случайный монитор (раз в минуту).\n"
        "🔹 `/makk` (или `макк`) - Показать твой аккаунт (баланс и кол-во).\n"
        "🔹 `/invv` (или `мои мониторы`) - Показать твой инвентарь.\n\n"
        "Удачи в сборе коллекции!"
    )

async def mkart(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обрабатывает команду /mkart и сообщение 'мкарточка'."""
    user_id = update.effective_user.id
    user = get_user(user_id)
    current_time = time.time()

    # Проверка перезарядки
    last_time = user.get("last_kart_time", 0)
    if current_time - last_time < COOLDOWN_SECONDS:
        remaining = int(COOLDOWN_SECONDS - (current_time - last_time))
        await update.message.reply_text(f"⌛️ Перезарядка! Подожди еще {remaining} сек.")
        return

    # Выдача монитора
    monitor_name = random.choice(list(MONITORS.keys()))
    monitor_data = MONITORS[monitor_name]
    monitor_price = monitor_data["price"]
    monitor_rarity = monitor_data["rarity"]
    rarity_emoji = RARITY_EMOJIS.get(monitor_rarity, "⚪")

    # Добавляем в инвентарь и обновляем время
    user["inventory"].append(monitor_name)
    user["last_kart_time"] = current_time
    save_data(user_data)  # Сохраняем данные

    # Форматируем цену с разделителями тысяч
    formatted_price = f"{monitor_price:,}".replace(",", ".")

    # Создаем кнопку "Продать"
    callback_data = f"sell:{monitor_name}"
    
    # Проверка длины callback_data
    if len(callback_data.encode('utf-8')) > 64:
        # Если имя слишком длинное, бот не сможет создать кнопку.
        await update.message.reply_text(
            f"🎉 Вам выпал новый монитор!\n\n"
            f"🖥️ {monitor_name}\n"
            f"{rarity_emoji} Редкость: {monitor_rarity} | Цена: {formatted_price} МОчек\n\n"
            f"Этот монитор слишком редкий, чтобы его можно было быстро продать кнопкой! "
            f"Он добавлен в твой /invv.",
            parse_mode=ParseMode.MARKDOWN,
        )
        return

    keyboard = [
        [InlineKeyboardButton("💰 Продать", callback_data=callback_data)]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        f"🎉 Вам выпал новый монитор!\n\n"
        f"🖥️ {monitor_name}\n"
        f"{rarity_emoji} Редкость: {monitor_rarity} | Цена: {formatted_price} МОчек",
        reply_markup=reply_markup,
        parse_mode=ParseMode.MARKDOWN,
    )

async def makk(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обрабатывает /makk и 'макк' - показывает аккаунт."""
    user_id = update.effective_user.id
    user = get_user(user_id)
    
    balance = user.get("balance", 0)
    monitor_count = len(user.get("inventory", []))

    # Форматируем баланс с разделителями тысяч
    formatted_balance = f"{balance:,}".replace(",", ".")

    await update.message.reply_text(
        f"**📊 Твой аккаунт:**\n\n"
        f"💰 Баланс: {formatted_balance} МОчек\n"
        f"🖥️ Мониторов в инвентаре: {monitor_count}",
        parse_mode=ParseMode.MARKDOWN,
    )

async def invv(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обрабатывает /invv и 'мои мониторы' - показывает инвентарь."""
    user_id = update.effective_user.id
    user = get_user(user_id)
    inventory = user.get("inventory", [])

    if not inventory:
        await update.message.reply_text("У тебя пока нет мониторов. \nНапиши /mkart или `мкарточка`, чтобы получить свой первый!")
        return

    # Считаем количество каждого монитора и группируем по редкостям
    monitor_counts = Counter(inventory)
    
    # Сортируем мониторы по редкости
    sorted_monitors = []
    for monitor, count in monitor_counts.items():
        monitor_data = MONITORS.get(monitor, {"price": "???", "rarity": "неизвестно"})
        sorted_monitors.append({
            "name": monitor,
            "count": count,
            "price": monitor_data["price"],
            "rarity": monitor_data["rarity"],
            "emoji": RARITY_EMOJIS.get(monitor_data["rarity"], "⚪")
        })
    
    # Сортируем по редкости (легендарные -> эпические -> редкие -> обычные)
    rarity_order = {"легендарный": 4, "эпический": 3, "редкий": 2, "обычный": 1}
    sorted_monitors.sort(key=lambda x: rarity_order.get(x["rarity"], 0), reverse=True)

    message_lines = ["**📦 Твои мониторы:**\n"]
    
    for monitor in sorted_monitors:
        formatted_price = f"{monitor['price']:,}".replace(",", ".")
        message_lines.append(
            f"{monitor['emoji']} **{monitor['name']}** (x{monitor['count']}) - {formatted_price} МОчек"
        )

    await update.message.reply_text(
        "\n".join(message_lines), 
        parse_mode=ParseMode.MARKDOWN
    )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обрабатывает нажатия на inline-кнопки."""
    query = update.callback_query
    await query.answer()  # Обязательно "ответить" на нажатие

    user_id = query.from_user.id
    user = get_user(user_id)

    # Разбираем данные из кнопки ("sell:ИМЯ_МОНИТОРА")
    try:
        action, monitor_name = query.data.split(":", 1)
    except (ValueError, TypeError):
        await query.edit_message_text("Ошибка! Некорректные данные кнопки.")
        return

    if action == "sell":
        # Ищем данные монитора в нашем словаре
        monitor_data = MONITORS.get(monitor_name)
        
        if monitor_data is None:
            await query.edit_message_text("Ошибка! Не могу найти данные этого монитора.")
            return

        monitor_price = monitor_data["price"]
        monitor_rarity = monitor_data["rarity"]
        rarity_emoji = RARITY_EMOJIS.get(monitor_rarity, "⚪")

        # Проверяем, есть ли у пользователя такой монитор
        if monitor_name in user["inventory"]:
            # Нашли - продаем
            user["inventory"].remove(monitor_name)  # Удаляем ОДИН экземпляр
            user["balance"] += monitor_price
            save_data(user_data)  # Сохраняем изменения

            # Форматируем цены с разделителями тысяч
            formatted_price = f"{monitor_price:,}".replace(",", ".")
            formatted_balance = f"{user['balance']:,}".replace(",", ".")

            await query.edit_message_text(
                f"✅ Вы успешно продали монитор!\n\n"
                f"🖥️ {monitor_name}\n"
                f"{rarity_emoji} Редкость: {monitor_rarity}\n"
                f"💵 Получено: {formatted_price} МОчек\n\n"
                f"💰 Новый баланс: {formatted_balance} МОчек",
                parse_mode=ParseMode.MARKDOWN,
            )
        else:
            # Если уже продал
            await query.edit_message_text(
                "🤔 Похоже, у тебя уже нет этого монитора. Возможно, ты его уже продал."
            )

def main():
    """Основная функция запуска бота."""
    if TOKEN == "YOUR_BOT_TOKEN_HERE":
        print("!!! ОШИБКА: Пожалуйста, вставь свой токен бота в переменную TOKEN !!!")
        return

    # Создаем приложение
    application = Application.builder().token(TOKEN).build()

    # Добавляем обработчики команд
    application.add_handler(CommandHandler("start", start))
    
    application.add_handler(CommandHandler("mkart", mkart))
    application.add_handler(MessageHandler(filters.TEXT & filters.Regex(r"(?i)^мкарточка$"), mkart))
    
    application.add_handler(CommandHandler("makk", makk))
    application.add_handler(MessageHandler(filters.TEXT & filters.Regex(r"(?i)^макк$"), makk))
    
    application.add_handler(CommandHandler("invv", invv))
    application.add_handler(MessageHandler(filters.TEXT & filters.Regex(r"(?i)^мои мониторы$"), invv))

    # Добавляем обработчик кнопок
    application.add_handler(CallbackQueryHandler(button_handler))

    # Запускаем бота
    print("Бот запускается...")
    application.run_polling()

if __name__ == "__main__":
    main()