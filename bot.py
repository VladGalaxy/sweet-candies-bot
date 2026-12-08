# ==========================================
# Проект: Telegram-бот для общения (Chat bot)
# Автор: VladGalaxy
# Описание: Бот помогает находить людей с общими 
# интересами для общения. Собирает базу, ищет 
# напарников по совпадениям и отправляет уведомления.
# ==========================================

import telebot
import json
import os

# --- НАСТРОЙКИ ---
# Внимание: Вставляй свой токен только локально для запуска!
TOKEN = "ТВОЙ_ТОКЕН_ЗДЕСЬ"
# Твой Telegram ID (узнать можно через команду /myid)
ADMIN_ID = "ТВОЙ_ID_ЗДЕСЬ" 

DB_FILE = 'users_db.json'

# --- РАБОТА С БАЗОЙ ДАННЫХ ---
def load_db():
    """Загружает базу данных из JSON файла."""
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

def save_db(data):
    """Сохраняет базу данных в JSON файл."""
    with open(DB_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

users_db = load_db()

# --- СПРАВОЧНИКИ ИНТЕРЕСОВ ---
hobbies_list = {
    "1": "Настольные игры 🎲", "2": "Музыка 🎸", "3": "Киберспорт 🎮",
    "4": "Спорт ⚽", "5": "IT / Программирование 💻", "6": "Кино / Сериалы / Аниме 🎬",
    "7": "Книги 📚", "8": "Творчество 🎨"
}

music_genres = ["Рок", "Поп", "Хип-хоп", "Классика", "Электронная", "Меломан"]
book_genres = ["Фантастика", "Детектив", "Романтика", "Фэнтези", "Научпоп", "Фантики про Подоляко В.В."]

bot = telebot.TeleBot(TOKEN)

# --- ЛОГИКА БОТА ---

def notify_existing_users(new_user_id):
    """Отправляет уведомления пользователям, если у них есть совпадения с новичком."""
    new_user_data = users_db[new_user_id]
    new_hobbies = new_user_data.get("hobbies", [])
    new_name = new_user_data.get("name")
    new_username = new_user_data.get("username")
    
    display_name = f"{new_name} (@{new_username})" if new_username else new_name
    
    for uid, data in users_db.items():
        if uid == new_user_id:
            continue
            
        other_hobbies = data.get("hobbies", [])
        matched_hobbies = [h for h in new_hobbies if h in other_hobbies]
        
        if matched_hobbies:
            matched_str = ", ".join(matched_hobbies)
            text = (
                f"🎉 Появился новый человек с такими же интересами!\n\n"
                f"👤 Имя: {display_name}\n"
                f"🎯 Совпало: {matched_str}\n\n"
                f"Напиши ему, чтобы пообщаться!"
            )
            try:
                bot.send_message(uid, text)
            except Exception:
                pass

def process_next_hobby(user_id):
    """Обрабатывает очередь увлечений для уточнения жанров."""
    pending = users_db[user_id].get("pending_hobbies", [])
    
    if not pending:
        users_db[user_id]["pending_hobbies"] = []
        bot.send_message(user_id, f"Отлично! Твои интересы: {', '.join(users_db[user_id]['hobbies'])}.")
        
        partner_info = find_partner(user_id)
        bot.send_message(user_id, partner_info)
        save_db(users_db)
        notify_existing_users(user_id)
        return

    current_hobby_id = pending.pop(0)
    users_db[user_id]["pending_hobbies"] = pending
    
    if current_hobby_id in ["2", "7"]:
        users_db[user_id]["current_hobby_id"] = current_hobby_id
        users_db[user_id]["awaiting_genre"] = True
        genres = music_genres if current_hobby_id == "2" else book_genres
        genres_text = "\n".join([f"{i+1}. {g}" for i, g in enumerate(genres)])
        
        hobby_name = hobbies_list[current_hobby_id]
        bot.send_message(user_id, f"Выбрал(а) {hobby_name}. Уточни жанр (напиши цифру):\n{genres_text}")
        save_db(users_db)
    else:
        users_db[user_id]["hobbies"].append(hobbies_list[current_hobby_id])
        save_db(users_db)
        process_next_hobby(user_id)

def find_partner(current_user_id):
    """Ищет собеседников по совпадению интересов."""
    current_hobbies = users_db[current_user_id].get("hobbies", [])
    candidates = []
    
    for other_id, other_data in users_db.items():
        if other_id == current_user_id:
            continue
        other_hobbies = other_data.get('hobbies', [])
        
        matched_hobbies = [h for h in current_hobbies if h in other_hobbies]
        
        if matched_hobbies:
            candidates.append((other_id, matched_hobbies))

    if not candidates:
        return "Пока никого с такими же интересами нет, но я записал тебя в базу!"

    candidates.sort(key=lambda x: -len(x[1]))
    
    result_text = f"🎯 Нашел {len(candidates)} человек(а):\n\n"
    
    for uid, matches in candidates:
        data = users_db[uid]
        name = data['name']
        username = data.get('username')
        display_name = f"{name} (@{username})" if username else name
        
        matched_str = ", ".join(matches)
        result_text += f"👥 {display_name}\n🎯 Совпало: {matched_str}\n\n"
    
    return result_text + "Выбирай любого из списка! 👆"

# --- ОБРАБОТЧИКИ КОМАНД ---

@bot.message_handler(commands=['start'])
def start_message(message):
    """Начало работы, сброс анкеты и ввод имени."""
    user_id = str(message.chat.id) 
    if user_id in users_db:
        del users_db[user_id]
    
    bot.send_message(user_id, "Привет! 👋 Я Chat bot.\nЯ помогаю находить людей с общими интересами для общения. Как тебя зовут?")
    save_db(users_db)

@bot.message_handler(commands=['myid'])
def get_my_id(message):
    """Помощь в получении своего Telegram ID."""
    bot.send_message(message.chat.id, f"Твой ID: {message.chat.id}")

# --- АДМИН-КОМАНДЫ ---

@bot.message_handler(commands=['all'])
def send_to_all(message):
    """Рассылка сообщения всем пользователям (только для админа)."""
    if str(message.chat.id) != ADMIN_ID:
        return
    
    parts = message.text.split(' ', 1)
    if len(parts) < 2:
        bot.reply_to(message, "❌ Напиши текст после команды. Пример: /all Всем привет!")
        return
        
    text_to_send = parts[1]
    sent_count = 0
    
    for uid in users_db.keys():
        try:
            bot.send_message(uid, text_to_send)
            sent_count += 1
        except Exception:
            pass
            
    bot.reply_to(message, f"✅ Рассылка завершена. Доставлено {sent_count} пользователям.")

@bot.message_handler(commands=['msg'])
def send_private_message(message):
    """Личное сообщение конкретному пользователю (только для админа)."""
    if str(message.chat.id) != ADMIN_ID:
        return
    
    parts = message.text.split(' ', 2)
    if len(parts) < 3:
        bot.reply_to(message, "❌ Неверный формат. Используй: /msg [ID] [Текст]")
        return

    target_id_str = parts[1]
    text_to_send = parts[2]

    try:
        target_id = int(target_id_str)
        bot.send_message(target_id, text_to_send)
        bot.reply_to(message, f"✅ Сообщение отправлено пользователю с ID {target_id}")
    except ValueError:
        bot.reply_to(message, "❌ Ошибка: ID должен быть числом.")
    except Exception:
        bot.reply_to(message, f"❌ Не удалось отправить. Возможно, пользователь заблокировал бота.")

@bot.message_handler(commands=['admin'])
def admin_panel(message):
    """Панель администратора: просмотр базы и удаление."""
    if str(message.chat.id) != ADMIN_ID:
        bot.send_message(message.chat.id, "У тебя нет прав администратора.")
        return

    text_parts = message.text.split()

    if len(text_parts) > 1 and text_parts[1].lower() == 'clear':
        users_db.clear()
        if os.path.exists(DB_FILE):
            os.remove(DB_FILE)
        bot.send_message(message.chat.id, "🗑 База данных полностью очищена!")
        return

    if len(text_parts) > 2 and text_parts[1].lower() == 'del':
        raw_id = text_parts[2]
        clean_id = "".join(filter(str.isdigit, raw_id))
        
        if clean_id in users_db:
            name = users_db[clean_id].get('name', 'Неизвестный')
            del users_db[clean_id]
            save_db(users_db)
            bot.send_message(message.chat.id, f"✅ Пользователь {name} (ID: {clean_id}) успешно удален из базы.")
        else:
            bot.send_message(message.chat.id, f"❌ Пользователь с ID '{clean_id}' не найден.")
        return

    if not users_db:
        bot.send_message(message.chat.id, "База пуста.")
        return
    
    stats = f"📊 Всего участников: {len(users_db)}\n\n"
    for uid, data in users_db.items():
        name = data['name']
        username = data.get('username')
        hobbies_text = ', '.join(data.get('hobbies', [])) if data.get('hobbies') else "—"
        display_name = f"{name} (@{username})" if username else name
        stats += f"🆔 ID: {uid}\n👤 {display_name}\nИнтересы: {hobbies_text}\n\n"
    
    bot.send_message(message.chat.id, stats)

# --- ОБРАБОТЧИК ТЕКСТА ---

@bot.message_handler(content_types=['text'])
def handle_text(message):
    """Обработка шагов регистрации."""
    user_id = str(message.chat.id) 
    text = message.text.strip()

    if text.startswith('/'):
        return

    # Шаг 1: Ввод имени
    if user_id not in users_db or 'name' not in users_db[user_id]:
        users_db[user_id] = {"name": text, "username": message.from_user.username, 
                             "hobbies": [], "awaiting_genre": False,
                             "current_hobby_id": None, "pending_hobbies": []}
        save_db(users_db)
        
        hobbies_text = "\n".join([f"{k}. {v}" for k, v in hobbies_list.items()])
        bot.send_message(user_id, f"Привет, {text}! 😎\nВыбери свои увлечения (напиши цифры через запятую):\n\n{hobbies_text}")
        return

    # Шаг 2: Ввод жанра
    elif users_db[user_id].get("awaiting_genre"):
        hobby_id = users_db[user_id]["current_hobby_id"]
        genres = music_genres if hobby_id == "2" else book_genres
        
        if text.isdigit() and 1 <= int(text) <= len(genres):
            genre = genres[int(text)-1]
            full_hobby = f"{hobbies_list[hobby_id]} ({genre})"
            users_db[user_id]["hobbies"].append(full_hobby)
            
            users_db[user_id]["awaiting_genre"] = False
            users_db[user_id]["current_hobby_id"] = None
            save_db(users_db)
            
            process_next_hobby(user_id)
        else:
            bot.send_message(user_id, "Ошибка. Напиши цифру из списка выше.")
        return

    # Шаг 3: Ввод списка хобби
    elif len(users_db[user_id].get("hobbies", [])) == 0 and not users_db[user_id].get("pending_hobbies"):
        chosen_nums = [n.strip() for n in text.replace(',', ' ').split()]
        valid_hobbies = [num for num in chosen_nums if num in hobbies_list]
        
        if not valid_hobbies:
            bot.send_message(user_id, "Ошибка. Введи цифры из списка (например: 1, 3, 5).")
            return
        
        users_db[user_id]["pending_hobbies"] = valid_hobbies
        save_db(users_db)
        
        process_next_hobby(user_id)
        return

    # Если пользователь уже в базе
    else:
        bot.send_message(user_id, "Ты уже в базе! Напиши /start, если хочешь заполнить анкету заново.")

# --- ЗАПУСК ---
if __name__ == '__main__':
    print("Chat bot запущен...")
    bot.infinity_polling()
