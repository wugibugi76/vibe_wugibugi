import sqlite3
import json
from datetime import datetime

import threading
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
        pass
        
    # [NEW] Discord Webhook 연동 로직
    discord_url = os.getenv("DISCORD_WEBHOOK_URL", "")
    if discord_url and discord_url.startswith("http"):
        color = 3447003 # 기본 파란색
        if "매수" in title:
            color = 5763719 # 초록 (성공/진입)
        elif "매도" in title or "익절" in title or "손절" in title:
            color = 15548997 # 빨강 (청산/경고)
        elif "비상" in title or "경고" in title or "락다운" in title:
            color = 16776960 # 노랑/주황 (위험)

        payload = {
            "embeds": [
                {
                    "title": title,
                    "description": message,
                    "color": color
                }
            ]
        }
        try:
            requests.post(discord_url, json=payload, timeout=3)
        except Exception as e:
            print(f"Discord 알람 전송 실패: {e}")


DB_FILE = "trading.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    # Create Trade Logs Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS trade_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            symbol TEXT,
            trade_type TEXT,
            price REAL,
            quantity INTEGER,
            profit_loss REAL,
            reason TEXT
        )
    ''')
    
    # [NEW] 매매 복기(자필 메모)용 영구 저장 테이블 신설
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS trade_memos (
            symbol TEXT PRIMARY KEY,
            memo_text TEXT,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()

def add_trade_log(symbol: str, trade_type: str, price: float, quantity: int, profit_loss: float = 0.0, reason: str = ""):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO trade_logs (timestamp, symbol, trade_type, price, quantity, profit_loss, reason)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (datetime.now().isoformat(), symbol, trade_type, price, quantity, profit_loss, reason))
    conn.commit()
    conn.close()

    # 스마트폰 푸시 알람 백그라운드 발송 (논블로킹)
    action_str = "매수" if trade_type.upper() == "BUY" else "매도"
    title_str = f"[AI 봇 {action_str} 체결 알림]"
    msg_str = f"종목: {symbol}\n체결가: {price:,.0f}원\n수량: {quantity}주\n사유: {reason}"
    
    if profit_loss != 0.0:
        msg_str += f"\n실현손익: {profit_loss:,.0f}원"
        
    threading.Thread(target=send_smartphone_alert, args=(title_str, msg_str), daemon=True).start()



def get_trade_logs():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM trade_logs ORDER BY id DESC LIMIT 50')
    rows = cursor.fetchall()
    conn.close()
    
    logs = []
    for row in rows:
        logs.append({
            "id": row[0],
            "timestamp": row[1],
            "symbol": row[2],
            "trade_type": row[3],
            "price": row[4],
            "quantity": row[5],
            "profit_loss": row[6],
            "reason": row[7]
        })
    return logs

def get_today_distinct_buy_count() -> int:
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    # 당일 새로 매수한 '고유 종목 개수'를 카운팅합니다.
    today_str = datetime.now().strftime("%Y-%m-%d")
    cursor.execute('''
        SELECT COUNT(DISTINCT symbol) FROM trade_logs 
        WHERE trade_type = 'BUY' 
        AND timestamp LIKE ?
    ''', (f"{today_str}%",))
    count = cursor.fetchone()[0]
    conn.close()
    return count

def get_profit_summary():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT symbol, SUM(profit_loss) as total_profit, COUNT(*) as trade_count
        FROM trade_logs
        WHERE trade_type = 'SELL' AND profit_loss != 0
        GROUP BY symbol
        ORDER BY total_profit DESC
    ''')
    rows = cursor.fetchall()
    conn.close()
    
    summary = []
    for row in rows:
        summary.append({
            "symbol": row[0],
            "total_profit": row[1],
            "trade_count": row[2]
        })
    return summary

def get_today_realized_profit():
    """오늘 당일 발생한 전체 실현손익을 합산하여 반환합니다 (MDD 검사용)"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT SUM(profit_loss)
        FROM trade_logs
        WHERE trade_type = 'SELL' 
        AND DATE(timestamp) = DATE('now', 'localtime')
    ''')
    row = cursor.fetchone()
    conn.close()
    return row[0] if row and row[0] is not None else 0.0

def get_trading_stats():
    """알고리즘 매매의 승률 및 평균 익/손절 금액 통계를 반환합니다."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # 1. 이긴 횟수 및 평균 익절금액
    cursor.execute("SELECT COUNT(*), AVG(profit_loss) FROM trade_logs WHERE trade_type='SELL' AND profit_loss > 0")
    win_row = cursor.fetchone()
    win_count = win_row[0] or 0
    avg_win = win_row[1] or 0.0
    
    # 2. 진 횟수 및 평균 손절금액
    cursor.execute("SELECT COUNT(*), AVG(profit_loss) FROM trade_logs WHERE trade_type='SELL' AND profit_loss <= 0")
    loss_row = cursor.fetchone()
    loss_count = loss_row[0] or 0
    avg_loss = loss_row[1] or 0.0
    
    conn.close()
    
    total_trades = win_count + loss_count
    win_rate = (win_count / total_trades * 100) if total_trades > 0 else 0.0
    
    return {
        "total_trades": total_trades,
        "win_rate": round(win_rate, 2),
        "avg_win": round(avg_win, 0),
        "avg_loss": round(avg_loss, 0)
    }

def save_memo(symbol: str, memo_text: str):
    """특정 종목에 대한 복기 메모를 작성하거나 업데이트합니다."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT OR REPLACE INTO trade_memos (symbol, memo_text, updated_at)
        VALUES (?, ?, CURRENT_TIMESTAMP)
    ''', (symbol, memo_text))
    conn.commit()
    conn.close()

def get_memo(symbol: str) -> str:
    """특정 종목에 대한 복기 메모를 조회합니다."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT memo_text FROM trade_memos WHERE symbol = ?", (symbol,))
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else ""
