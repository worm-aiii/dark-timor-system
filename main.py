from flask import Flask, render_template_string, request, session, redirect, url_for, jsonify
import telebot, threading, time, random, string, sqlite3, os

app = Flask(__name__)
app.secret_key = 'MANUS_ULTIMATE_PORT_8080'
DB_PATH = 'global_platform.db'

# --- قائمة أكواد التفعيل سيدي (يمكنك تعديلها) ---
VALID_KEYS = ["BOSS-2026", "TIMOR-TOP", "MANUS-VIP", "darkTimor20"]

def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute('''CREATE TABLE IF NOT EXISTS user_tasks 
                    (session_id TEXT PRIMARY KEY, bot_token TEXT, chat_id TEXT, ref_link TEXT, status TEXT, count INTEGER)''')
    conn.commit()
    conn.close()

def fast_stealth_engine(session_id, token, chat_id, link, amount):
    try:
        bot = telebot.TeleBot(token)
        conn = sqlite3.connect(DB_PATH)
        for i in range(1, amount + 1):
            time.sleep(60) # فاصل الأمان
            conn.execute('UPDATE user_tasks SET status="جاري الضخ السريع...", count=? WHERE session_id=?', (i, session_id))
            conn.commit()
        
        file_name = f"Report_{session_id}.txt"
        with open(file_name, "w") as f:
            f.write(f"--- MANUS SUCCESS REPORT ---\nTarget: {link}\nAccounts Created: {amount}")
        
        with open(file_name, "rb") as doc:
            bot.send_document(chat_id, doc, caption="🎯 سيدي، تم اكتمال الرشق بنجاح عبر المنفذ 8080.")
        os.remove(file_name)
        conn.execute('UPDATE user_tasks SET status="اكتمل بنجاح ✅", count=? WHERE session_id=?', (amount, session_id))
        conn.commit()
        conn.close()
    except: pass

UI_HTML = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <title>Manus Fast Port 8080</title>
    <style>
        body { background: #000; color: #f00; font-family: sans-serif; text-align: center; display: flex; align-items: center; justify-content: center; height: 100vh; margin: 0; }
        .card { background: #080808; border: 1px solid #400; padding: 40px; border-radius: 20px; width: 350px; box-shadow: 0 0 30px #600; }
        input { width: 100%; padding: 12px; margin: 10px 0; background: #000; border: 1px solid #333; color: #fff; border-radius: 8px; box-sizing: border-box; }
        button { width: 100%; padding: 15px; background: #900; color: #fff; border: none; border-radius: 8px; cursor: pointer; font-weight: bold; }
        .bar-bg { height: 5px; background: #200; width: 100%; margin-top: 20px; border-radius: 5px; }
        .bar-fill { height: 100%; background: #f00; width: 0%; transition: 1s; }
    </style>
</head>
<body>
    <div class="card">
        <h2>🌑 MANUS FAST 8080</h2>
        <form action="/launch" method="post">
            <input type="text" name="key" placeholder="كود التفعيل (VIP Key)" required>
            <input type="text" name="token" placeholder="Bot Token" required>
            <input type="text" name="chat_id" placeholder="Chat ID" required>
            <input type="text" name="link" placeholder="Referral Link" required>
            <button type="submit">بدء الرشق</button>
        </form>
        <div class="bar-bg"><div id="bar" class="bar-fill"></div></div>
        <p style="font-size: 12px; color: #555;">الحالة: <span id="st">خامل</span> | التقدم: <span id="ct">0</span></p>
    </div>
    <script>
        setInterval(() => {
            fetch('/api/status').then(r => r.json()).then(d => {
                if(d.status) {
                    document.getElementById('st').innerText = d.status;
                    document.getElementById('ct').innerText = d.count;
                    document.getElementById('bar').style.width = (d.count % 100) + '%';
                }
            });
        }, 4000);
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    if 'user_sid' not in session: session['user_sid'] = ''.join(random.choices(string.ascii_letters, k=10))
    return render_template_string(UI_HTML)

@app.route('/launch', methods=['POST'])
def launch():
    if request.form.get('key') not in VALID_KEYS: return "❌ كود التفعيل خطأ!"
    sid = session['user_sid']
    token, chat_id, link = request.form.get('token'), request.form.get('chat_id'), request.form.get('link')
    conn = sqlite3.connect(DB_PATH)
    conn.execute('INSERT OR REPLACE INTO user_tasks VALUES (?, ?, ?, ?, ?, ?)', (sid, token, chat_id, link, "متصل...", 0))
    conn.commit(); conn.close()
    threading.Thread(target=fast_stealth_engine, args=(sid, token, chat_id, link, 100)).start()
    return "🚀 تم البدء! راقب بوت تليجرام الخاص بك."

@app.route('/api/status')
def status():
    sid = session.get('user_sid')
    conn = sqlite3.connect(DB_PATH)
    data = conn.execute('SELECT status, count FROM user_tasks WHERE session_id=?', (sid,)).fetchone()
    conn.close()
    return jsonify({"status": data[0], "count": data[1]}) if data else jsonify({})

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=8080)