import telebot
import random
import json
import os

# --- Настройки ---
# Бот возьмет токен из переменной окружения BOT_TOKEN.
# При запуске в консоли введи команду: BOT_TOKEN="твой_токен" python bot.py
TOKEN = os.environ.get('BOT_TOKEN')
if not TOKEN:
    # Если переменная не задана, выведем ошибку и остановимся
    print("Ошибка: Не задана переменная окружения BOT_TOKEN")
    exit(1)

ADMIN_ID = 6746697824
DB_FILE = 'users_db.json'

# --- Загрузка/сохранение базы ---
def load_db():
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

def save_db(data):
    with open(DB_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

users_db = load_db()

hobbies_list = {
    "1": "Настольные игры 🎲", "2": "Музыка 🎸", "3": "Киберспорт 🎮",
    "4": "Спорт ⚽", "5": "IT / Программирование 💻", "6": "Кино / Сериалы 🎬",
    "7": "Книги / Аниме 📚", "8": "Творчество 🎨"
}

bot = telebot.TeleBot(TOKEN)

@bot.message_handler(commands=['myid'])
def get_my_id(message):
    bot.send_message(message.chat.id, f"Твой ID: {message.chat.id}")

@bot.message_handler(commands=['admin'])
def admin_panel(message):
    if message.chat.id != ADMIN_ID:
        bot.send_message(message.chat.id, "У вас нет прав администратора.")
        return
    if not users_db:
        bot.send_message(message.chat.id, "База пуста.")
        return
    stats = f"📊 Всего участников: {len(users_db)}\n\n"
    for uid, data in users_db.items():
        name = data['name']
        username = data.get('username')
        if username:
            display_name = f"{name} (@{username})"
        else:
            display_name = name
        stats += f"👤 {display_name}\nИнтересы: {', '.join(data['hobbies'])}\n\n"
    bot.send_message(message.chat.id, stats)
    save_db(users_db)

@bot.message_handler(commands=['start'])
def start_message(message):
    user_id = message.chat.id
    if user_id in users_db:
        del users_db[user_id]
    
    tg_username = message.from_user.username
    bot.send_message(user_id, "Привет! 👋 Меня зовут **Sweet Candies** (Сладкие конфетки) 🍬.\nЯ бот проекта «Своя среда».\nДавай найдем тебе напарника! Как тебя зовут?", parse_mode='Markdown')
    save_db(users_db)

@bot.message_handler(content_types=['text'])
def handle_text(message):
    user_id = message.chat.id
    text = message.text.strip()

    if text.startswith('/'):
        return

    if user_id not in users_db:
        tg_username = message.from_user.username
        users_db[user_id] = {"name": text, "username": tg_username, "hobbies": []}
        hobbies_text = "\n".join([f"{k}. {v}" for k, v in hobbies_list.items()])
        bot.send_message(user_id, f"Приятно познакомиться, {text}! 😎\nВыбери увлечения (напиши цифры через запятую):\n\n{hobbies_text}")
        save_db(users_db)

    elif len(users_db[user_id]["hobbies"]) == 0:
        chosen_nums = [n.strip() for n in text.replace(',', ' ').split()]
        chosen_hobbies = [hobbies_list[n] for n in chosen_nums if n in hobbies_list]
        
        if chosen_hobbies:
            users_db[user_id]["hobbies"] = chosen_hobbies
            bot.send_message(user_id, f"Отлично! Твои интересы: {', '.join(chosen_hobbies)}.")
            bot.send_message(user_id, "Сейчас я ищу тебе напарника с такими же интересами... 🔄")
            
            partner_info = find_partner(user_id)
            bot.send_message(user_id, partner_info)
            bot.send_message(user_id, "🗓 Наши главные встречи проходят по СРЕДАМ! Приходи!")
            save_db(users_db)
        else:
            bot.send_message(user_id, "Ошибка. Введи цифры из списка (например: 1, 3, 5).")

def find_partner(current_user_id):
    current_hobbies = users_db[current_user_id]["hobbies"]
    best_matches = []
    max_matches = 0

    for other_id, other_data in users_db.items():
        if other_id == current_user_id:
            continue
        
        matches = sum(1 for h in current_hobbies if h in other_data["hobbies"])
                
        if matches > max_matches:
            max_matches = matches
            best_matches = [other_data]
        elif matches == max_matches and matches > 0:
            best_matches.append(other_data)

    if best_matches:
        chosen_partner_data = random.choice(best_matches) 
        partner_name = chosen_partner_data['name']
        partner_username = chosen_partner_data.get('username')
        
        if partner_username:
            partner_display = f"{partner_name} (@{partner_username})"
        else:
            partner_display = partner_name
            
        return f"🎯 Нашел! Твой напарник — {partner_display}. Вы совпали по {max_matches} интересам!"
    else:
        return "Пока никого с такими же интересами нет, но я тебя запомнил!"

print("Бот Sweet Candies запущен...")
bot.infinity_polling()
