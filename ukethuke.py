import csv
import os
import requests
from datetime import datetime
from flask import Flask, render_template, jsonify, request

app = Flask(__name__)

CSV_PATH = os.path.join('danin_qr', 'members.csv')

# 🛠️ [超重要] あなたのチャネルアクセストークン（長いやつ）をここに貼ってください
LINE_CHANNEL_ACCESS_TOKEN = "tU2sI3cVVP0utpSGkVLc1T/LL5U743+xwbjTzbjGescdPhcD69nq1ss4GexEic4zyHei0mXbykLRCS1ePgFC8Z4pvUlz1vNxjwx9bxFOIL3qxEcDI0TLhhNuK8Ln3J4YgtbL77WIGyFYM3CGXG25xQdB04t89/1O/w1cDnyilFU="

# 🛠️ [超重要] あなたのユーザーID（Uから始まるやつ）をここに貼ってください
LINE_USER_ID = "U01a10789d36fb8730c43a907aaec2a60"

# 🚀 あなたの今の最新のngrokのURLを入れておいたピヨ！
NGROK_URL = "https://impish-upcoming-framing.ngrok-free.dev"

ROLE_MAP = {
    "主催": "0", "副主催": "1", "助手": "2", "キャスト": "3",
    "照明": "4", "音響": "5", "運営（広報）": "6", "運営（運営）": "7",
    "大道具": "8", "衣装": "9"
}

members_dict = {}

try:
    if os.path.exists(CSV_PATH):
        with open(CSV_PATH, mode='r', encoding='utf-8-sig') as f:
            reader = csv.reader(f)
            next(reader, None)
            start_num = 10
            for i, row in enumerate(reader):
                if row and len(row) >= 2:
                    name = row[0].strip()
                    role = row[1].strip()
                    age = "00"
                    if len(row) >= 4 and row[3].strip().isdigit():
                        age = row[3].strip()
                    elif len(row) >= 3 and row[2].strip().isdigit():
                        age = row[2].strip()
                    
                    age_code = f"{int(age):02d}"
                    role_code = ROLE_MAP.get(role, "3")
                    seq_code = str(start_num + i)
                    generated_id = f"{age_code}{role_code}{seq_code}"
                    members_dict[generated_id] = name
        print(f"【成功】『{CSV_PATH}』を正常に読み込みました！")
except Exception as e:
    print(f"【エラー】CSV読み込み失敗: {e}")

def send_line_notification(name, now_time):
    if LINE_CHANNEL_ACCESS_TOKEN == "ここにチャネルアクセストークンを貼る" or LINE_USER_ID == "ここにあなたのユーザーIDを貼る":
        print("⚠️ LINEの設定が未完了のため、通知をスキップしましたピヨ。")
        return

    url = "https://api.line.me/v2/bot/message/push"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {LINE_CHANNEL_ACCESS_TOKEN}"
    }
    
    text_message = f"🎭 出勤通知\n【{name}】さんが出勤しましたピヨ！🐣\n⏰ 時刻: {now_time}\n\n👇本日の出席表はこちら\n{NGROK_URL}/log"
    
    payload = {
        "to": LINE_USER_ID,
        "messages": [
            {
                "type": "text",
                "text": text_message
            }
        ]
    }
    
    try:
        res = requests.post(url, headers=headers, json=payload)
        if res.status_code == 200:
            print(f"🚀 【公式LINE通知】 {name}さんの出勤を通知しました！")
        else:
            print(f"❌ LINE送信エラー: {res.status_code}")
    except Exception as e:
        print(f"❌ LINE通知に失敗しました: {e}")

def record_attendance(name):
    today_str = datetime.now().strftime('%Y-%m-%d')
    log_filename = f"attendance_{today_str}.csv"
    log_path = os.path.join('danin_qr', log_filename)
    now_time = datetime.now().strftime('%H:%M:%S')
    
    file_exists = os.path.exists(log_path)
    with open(log_path, mode='a', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["時刻", "名前"])
        writer.writerow([now_time, name])
        
    print(f"📝 【日別ログ記録】 {log_filename} ── ⏰ {now_time} ── {name} さん")
    
    send_line_notification(name, now_time)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/log')
def show_log():
    today_str = datetime.now().strftime('%Y-%m-%d')
    log_filename = f"attendance_{today_str}.csv"
    log_path = os.path.join('danin_qr', log_filename)
    
    logs = []
    if os.path.exists(log_path):
        with open(log_path, mode='r', encoding='utf-8-sig') as f:
            reader = csv.reader(f)
            next(reader, None)
            for row in reader:
                if len(row) >= 2:
                    logs.append(row)
                    
    logs.reverse()
    return render_template('log.html', logs=logs, date=today_str)

@app.route('/scan', methods=['POST'])
def scan():
    data = request.json
    qr_data = data.get('code', '').strip()

    if qr_data in members_dict:
        name = members_dict[qr_data]
        record_attendance(name)
        return jsonify({"status": "success", "name": name, "message": f"✨ [OK] {name}さん、入室許可！"})
    else:
        return jsonify({"status": "error", "message": f"❌ 未登録です: ({qr_data})"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)