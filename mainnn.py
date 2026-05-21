import time
import requests

# =========================================================
# ⚠️ O'Z KALITLARINGIZNI SHU YERGA YOZING:
API_TOKEN = '8944690228:AAEweDN7IU2NbAkgZD16aSU1GXtWbu2X1aA'
VIRUSTOTAL_KEY = '9816d4bd0effaf4a95d8066b604af40031d9728ba37efc4f33215c667f8d45e3'
# =========================================================

BASE_URL = f"https://api.telegram.org/bot{API_TOKEN}"

def get_updates(offset=None):
    url = f"{BASE_URL}/getUpdates?timeout=100"
    if offset:
        url += f"&offset={offset}"
    try:
        response = requests.get(url, timeout=110)
        return response.json()
    except Exception as e:
        return None

def send_message(chat_id, text):
    url = f"{BASE_URL}/sendMessage"
    payload = {"chat_id": chat_id, "text": text, "parse_mode": "Markdown"}
    try: 
        requests.post(url, json=payload, timeout=10)
    except Exception as e: 
        pass

def check_link_vt(url_to_check):
    vt_url = "https://www.virustotal.com/api/v3/urls"
    payload = {"url": url_to_check}
    headers = {
        "accept": "application/json", 
        "x-apikey": VIRUSTOTAL_KEY, 
        "content-type": "application/x-www-form-urlencoded"
    }
    try:
        res = requests.post(vt_url, data=payload, headers=headers, timeout=15)
        if res.status_code == 200:
            analysis_id = res.json()['data']['id']
            analysis_url = f"https://www.virustotal.com/api/v3/analyses/{analysis_id}"
            result_res = requests.get(analysis_url, headers={"x-apikey": VIRUSTOTAL_KEY}, timeout=15)
            return result_res.json()['data']['attributes']['stats']
    except Exception as e: 
        return None

def main_bot():
    print("🤖 Antivirus bot xabarlarni kutmoqda...")
    last_update_id = None
    while True:
        updates = get_updates(last_update_id)
        if updates and "result" in updates:
            for update in updates["result"]:
                last_update_id = update["update_id"] + 1
                if "message" in update and "text" in update["message"]:
                    chat_id = update["message"]["chat"]["id"]
                    text = update["message"]["text"]
                    
                    if text in ['/start', '/help']:
                        send_message(chat_id, "Salom! Menga link yuboring, virusga tekshirib beraman.")
                    elif text.startswith(('http://', 'https://')):
                        send_message(chat_id, "🔍 Tekshirilmoqda...")
                        stats = check_link_vt(text)
                        if stats:
                            malicious = stats['malicious']
                            report = (
                                f"📊 *Natija:*\n\n"
                                f"🔴 Zararli: {malicious}\n"
                                f"🟡 Shubhali: {stats['suspicious']}\n"
                                f"🟢 Xavfsiz: {stats['harmless']}\n\n"
                            )
                            if malicious > 0:
                                report += "⚠️ *Zararli havola!*"
                            else:
                                report += "✅ *Havola toza.*"
                            send_message(chat_id, report)
                        else:
                            send_message(chat_id, "Xatolik yuz berdi yoki VirusTotal API limiti tugadi.")
        time.sleep(1)

if __name__ == '__main__':
    main_bot()
