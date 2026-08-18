import telebot
from telebot import types
import sqlite3

TOKEN = '8990361719:AAFz_MiEx09AtNsN9559iQEk4tfUqXdI64c'
GROUP_LINK = "Https://t.me/DoubleEAClippingHub"
CURRENT_VIDEO_URL = "Https://vt.tiktok.com/ZSV2Xd1Y2/"

bot = telebot.TeleBot(TOKEN)

# قاموس مؤقت لتخزين بيانات عملية السحب لكل مستخدم
user_withdraw_data = {}

def init_db():
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            balance REAL DEFAULT 0.0,
            referred_by INTEGER
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS claimed_gifts (
            user_id INTEGER,
            video_url TEXT,
            PRIMARY KEY (user_id, video_url)
        )
    ''')
    conn.commit()
    conn.close()

init_db()

def get_balance(user_id):
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute('SELECT balance FROM users WHERE user_id = ?', (user_id,))
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else 0.0

def add_balance(user_id, amount):
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute('INSERT OR IGNORE INTO users (user_id, balance) VALUES (?, 0.0)', (user_id,))
    cursor.execute('UPDATE users SET balance = balance + ? WHERE user_id = ?', (amount, user_id))
    conn.commit()
    conn.close()

def has_claimed_video(user_id, video_url):
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute('SELECT 1 FROM claimed_gifts WHERE user_id = ? AND video_url = ?', (user_id, video_url))
    row = cursor.fetchone()
    conn.close()
    return row is not None

def mark_video_claimed(user_id, video_url):
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute('INSERT OR IGNORE INTO claimed_gifts (user_id, video_url) VALUES (?, ?)', (user_id, video_url))
    conn.commit()
    conn.close()

# القوائم
def main_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row(types.KeyboardButton("رصيد الحساب 🍥"))
    markup.row(types.KeyboardButton("دعوة الاصدقاء 🗣"), types.KeyboardButton("الهدية 🎁"))
    markup.row(types.KeyboardButton("طريقة الربح من البوت"), types.KeyboardButton("سحب الرصيد 💰"))
    return markup

def withdraw_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row(types.KeyboardButton("اتصالات كاش 🇪🇬"))
    markup.row(types.KeyboardButton("telecomegypt 🇪🇬"))
    markup.row(types.KeyboardButton("orange 🇪🇬"))
    markup.row(types.KeyboardButton("instaPay 🇪🇬"))
    markup.row(types.KeyboardButton("فودافون كاش 🇪🇬"))
    markup.row(types.KeyboardButton("بنك الاهلي 🇪🇬"))
    markup.row(types.KeyboardButton("البنك الوطني الجزائري 🇩🇿"))
    markup.row(types.KeyboardButton("🔝 القائمة الرئيسية"))
    return markup

def confirm_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row(types.KeyboardButton("تأكيد ✅"), types.KeyboardButton("🚫 إلغاء"))
    return markup

@bot.message_handler(commands=['start'])
def start(message):
    user_id = message.from_user.id
    args = message.text.split()
    
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute('SELECT user_id FROM users WHERE user_id = ?', (user_id,))
    row = cursor.fetchone()
    
    if row is None:
        referrer_id = int(args[1]) if len(args) > 1 and args[1].isdigit() and int(args[1]) != user_id else None
        cursor.execute('INSERT INTO users (user_id, balance, referred_by) VALUES (?, ?, ?)', (user_id, 0.0, referrer_id))
        conn.commit()
        
        if referrer_id:
            cursor.execute('UPDATE users SET balance = balance + 100 WHERE user_id = ?', (referrer_id,))
            conn.commit()
            try:
                bot.send_message(referrer_id, "🎉 انضم شخص جديد عن طريق رابطك وتم إضافة 100 جنيه إلى رصيدك!")
            except:
                pass
    conn.close()

    bot.send_message(message.chat.id, "أهلاً بك في بوت الربح! اختار من القائمة بالأسفل:", reply_markup=main_menu())

@bot.message_handler(func=lambda m: m.text == "رصيد الحساب 🍥")
def show_balance(message):
    user_id = message.from_user.id
    bal = get_balance(user_id)
    text_msg = (
        f"🙋‍♂️ أهلاً بك يا {message.from_user.first_name}\n\n"
        f"💰 رصيدك الحالي هو: **{bal:.2f} EGP**\n\n"
        f"استمر في مشاهدة الفيديوهات ودعوة أصدقائك لزيادة رصيدك!"
    )
    bot.reply_to(message, text_msg, parse_mode="Markdown")

@bot.message_handler(func=lambda m: m.text == "دعوة الاصدقاء 🗣")
def invite_friends(message):
    bot_info = bot.get_me()
    ref_link = f"https://t.me/{bot_info.username}?start={message.from_user.id}"
    msg = (
        f"قم بنسخ الرابط الخاص بك وإرساله إلى أصدقائك:\n\n"
        f"`{ref_link}`\n\n"
        f"عندما يقوم شخص جديد بالدخول على رابطك الخاص سوف تحصل على رصيد مجاني بقيمة 100 EGP!"
    )
    bot.reply_to(message, msg, parse_mode="Markdown")

@bot.message_handler(func=lambda m: m.text == "الهدية 🎁")
def send_gift(message):
    markup = types.InlineKeyboardMarkup(row_width=1)
    btn_link = types.InlineKeyboardButton(text="🎬 اضغط هنا لمشاهدة الفيديو", url=CURRENT_VIDEO_URL)
    btn_confirm = types.InlineKeyboardButton(text="✅ تم مشاهدة الفيديو واستلام الهدية", callback_data="claim_reward")
    markup.add(btn_link, btn_confirm)
    bot.reply_to(message, "شاهد الفيديو للحصول على المكافأة ثم اضغط على زر التأكيد بالأسفل:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == "claim_reward")
def claim_reward(call):
    user_id = call.from_user.id
    if has_claimed_video(user_id, CURRENT_VIDEO_URL):
        bot.answer_callback_query(call.id, text="❌ لقد قمت باستلام مكافأة هذا الفيديو بالفعل!", show_alert=True)
    else:
        add_balance(user_id, 25.0)
        mark_video_claimed(user_id, CURRENT_VIDEO_URL)
        new_bal = get_balance(user_id)
        bot.answer_callback_query(call.id, text="تمت إضافة 25 جنيه إلى رصيدك!")
        bot.send_message(call.message.chat.id, f"لقد حصلت على 25 EGP 🥳\nإجمالي رصيدك الآن: {new_bal:.2f} EGP\n\nانتظر الفيديو القادم لمكافأة جديدة!")

@bot.message_handler(func=lambda m: m.text == "طريقة الربح من البوت")
def earning_method(message):
    msg = (
        "الربح من البوت يا صديقى عن طريق مشاهدة الفيديوهات وكل ما شاهدت فيديوهات اكتر كل م كسبت فلوس اكتر "
        "وكل ما شاركت اللينك بتاعك تقدر تزود فرصتك فى انك تسحب فلوسك بشكل اسرع\n\n"
        "انضم للجروب علشان تتابع ارباحك اول ب أول"
    )
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("انضم لجروب المتابعة 📢", url=GROUP_LINK))
    bot.reply_to(message, msg, reply_markup=markup)

# --- نظام السحب الكامل بالخطوات ---

@bot.message_handler(func=lambda m: m.text == "سحب الرصيد 💰")
def withdraw_start(message):
    bot.send_message(message.chat.id, "يرجى اختيار طريقة السحب من القائمة في الأسفل 👇", reply_markup=withdraw_menu())

@bot.message_handler(func=lambda m: m.text in [
    "اتصالات كاش 🇪🇬", "telecomegypt 🇪🇬", "orange 🇪🇬", 
    "instaPay 🇪🇬", "فودافون كاش 🇪🇬", "بنك الاهلي 🇪🇬", "البنك الوطني الجزائري 🇩🇿"
])
def step_select_method(message):
    if message.text in ["🔝 القائمة الرئيسية", "🚫 إلغاء"]:
        bot.send_message(message.chat.id, "تمت العودة للقائمة الرئيسية.", reply_markup=main_menu())
        return

    user_withdraw_data[message.chat.id] = {'method': message.text}
    msg_text = (
        "قائمتك:\n\n"
        "اقل مبلغ للسحب هو 10000 جنيه مصري\n\n"
        "الرجاء ادخال المبلغ الذي تريد سحبه بالأرقام فقط.\n\n"
        "• اقصى مبلغ مسموح بسحبه هو 20000 جنيه كل يوم."
    )
    msg = bot.send_message(message.chat.id, msg_text)
    bot.register_next_step_handler(msg, step_get_amount)

def step_get_amount(message):
    if message.text in ["🔝 القائمة الرئيسية", "🚫 إلغاء"]:
        bot.send_message(message.chat.id, "تمت العودة للقائمة الرئيسية.", reply_markup=main_menu())
        return

    if not message.text.isdigit():
        msg = bot.send_message(message.chat.id, "الرجاء ادخال المبلغ بالأرقام فقط!")
        bot.register_next_step_handler(msg, step_get_amount)
        return

    amount = int(message.text)
    user_withdraw_data[message.chat.id]['amount'] = amount

    msg = bot.send_message(message.chat.id, "الان يرجى ادخال معلومات السحب في رسالة واحدة")
    bot.register_next_step_handler(msg, step_get_info)

def step_get_info(message):
    if message.text in ["🔝 القائمة الرئيسية", "🚫 إلغاء"]:
        bot.send_message(message.chat.id, "تمت العودة للقائمة الرئيسية.", reply_markup=main_menu())
        return

    user_withdraw_data[message.chat.id]['info'] = message.text
    amount = user_withdraw_data[message.chat.id]['amount']

    msg_confirm = (
        f"هل انت متأكد من سحب مبلغ {amount} جنيه مصري من رصيد حسابك؟\n\n"
        "اضغط تأكيد أو إلغاء من القائمة في الاسفل"
    )
    bot.send_message(message.chat.id, msg_confirm, reply_markup=confirm_menu())

@bot.message_handler(func=lambda m: m.text in ["تأكيد ✅", "🚫 إلغاء"])
def process_confirmation(message):
    if message.text == "🚫 إلغاء" or message.chat.id not in user_withdraw_data:
        bot.send_message(message.chat.id, "تم إلغاء عملية السحب.", reply_markup=main_menu())
        return

    user_id = message.from_user.id
    data = user_withdraw_data[user_id]
    amount = data['amount']
    current_bal = get_balance(user_id)

    # التحقق من الرصيد
    if current_bal < amount:
        bot_info = bot.get_me()
        ref_link = f"https://t.me/{bot_info.username}?start={user_id}"
        
        fail_msg = (
            "لا يمكنك سحب أكثر مما تملك.\n\n"
            f"رصيدك هو {current_bal:.0f}\n\n"
            "• اقل مبلغ يسمح لك بسحبة هو 10000 EGP (جنيه مصري 🇪🇬)\n\n"
            f"رابط الدعوة الخاص بك هو:\n"
            f"{ref_link}\n\n"
            "قم بدعوة الاصدقاء لربح المزيد وستتمكن من السحب بكل سهولة عند وصولك إلى 10000 جنيه"
        )
        bot.send_message(message.chat.id, fail_msg, reply_markup=main_menu())
    else:
        # خصم المبلغ وإرسال النجاح
        add_balance(user_id, -amount)
        bot.send_message(
            message.chat.id, 
            f"✅ تم تقديم طلب سحب مبلغ {amount} جنيه بنجاح! جارٍ مراجعة الطلب وتحويل المبلغ فوراً.", 
            reply_markup=main_menu()
        )
    
    # تفريغ بيانات الجلسة المؤقتة
    user_withdraw_data.pop(message.chat.id, None)

@bot.message_handler(func=lambda m: m.text == "🔝 القائمة الرئيسية")
def back_main(message):
    bot.send_message(message.chat.id, "تمت العودة للقائمة الرئيسية.", reply_markup=main_menu())

bot.infinity_polling(timeout=10, long_polling_timeout=5)
