import os
import re

def install_ntfy_alerts(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    injection = """import threading
import requests
import os
from dotenv import load_dotenv

load_dotenv()

def send_smartphone_alert(title: str, message: str):
    # .env 파일에서 NTFY_TOPIC을 읽어오거나, 없으면 기본값 vibe_trade_alert_{랜덤보단고정}
    topic = os.getenv("NTFY_TOPIC", "vibe_trade_alert_999")
    url = f"https://ntfy.sh/{topic}"
    
    # Header params for ntfy to support UTF-8 strings
    headers = {
        "Title": title.encode('utf-8'),
        "Tags": "chart_with_upwards_trend,money_with_wings,robot"
    }
    
    try:
        # Use requests to send a push notification effortlessly without blocking
        requests.post(url, data=message.encode('utf-8'), headers=headers, timeout=3)
    except Exception as e:
        print(f"NTFY 알람 전송 실패: {e}")
"""

    if "send_smartphone_alert" not in content:
        # Inject at the top right after the existing imports
        target = "from datetime import datetime\n"
        if target in content:
            content = content.replace(target, target + "\n" + injection + "\n")

    # Inject inside add_trade_log before returning
    hook_injection = """
    # 스마트폰 푸시 알람 백그라운드 발송 (논블로킹)
    action_str = "매수" if trade_type.upper() == "BUY" else "매도"
    title_str = f"[AI 봇 {action_str} 체결 알림]"
    msg_str = f"종목: {symbol}\\n체결가: {price:,.0f}원\\n수량: {quantity}주\\n사유: {reason}"
    
    if profit_loss != 0.0:
        msg_str += f"\\n실현손익: {profit_loss:,.0f}원"
        
    threading.Thread(target=send_smartphone_alert, args=(title_str, msg_str), daemon=True).start()
"""

    if "send_smartphone_alert" not in content.split("conn.close()")[1] and "add_trade_log" in content:
        # We need to inject at the end of add_trade_log which is:
        #    conn.commit()
        #    conn.close()
        
        target_hook = "    conn.commit()\n    conn.close()"
        parts = content.split('def get_trade_logs():')
        if len(parts) == 2:
            top_part = parts[0]
            if target_hook in top_part:
                # Replace the LAST occurrence of target_hook in top_part
                idx = top_part.rfind(target_hook)
                if idx != -1:
                    new_top = top_part[:idx + len(target_hook)] + "\n" + hook_injection + "\n" + top_part[idx + len(target_hook):]
                    content = new_top + "def get_trade_logs():" + parts[1]

                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.write(content)
                        print(f"Patched database.py for SmartPhone Alerts in {file_path}")

install_ntfy_alerts('/Users/changwookgil/Desktop/바이브코딩/주식 관리/backend/database.py')
