from fastapi import FastAPI, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os
from pydantic import BaseModel
import asyncio
from dotenv import set_key, find_dotenv
import database
from mock_broker import broker
from scheduler import bot
from threading import Lock
trade_lock = Lock()

import time
last_kis_health_check = 0
last_kis_health_result = {"status": "ERROR", "message": "초기화 대기"}

app = FastAPI(title="AI-Trader Backend")

# CORS setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize DB
database.init_db()

class ConfigUpdate(BaseModel):
    is_running: bool
    target_profit_rate: float
    stop_loss_rate: float

class DepositRequest(BaseModel):
    amount: float

class BankConfigModel(BaseModel):
    bank_name: str
    account_num: str
    amount: str

class KisConfigModel(BaseModel):
    trade_mode: str
    api_key: str
    secret_key: str
    account_num: str

@app.on_event("startup")
async def startup_event():
    # 백그라운드에서 스케줄러(봇) 시작
    asyncio.create_task(bot.run())

@app.get("/api/portfolio")
def get_portfolio():
    return broker.get_portfolio_summary()

@app.get("/api/logs")
def get_logs():
    return {"logs": database.get_trade_logs()}

@app.get("/api/config")
def get_config():
    return {
        "is_running": bot.is_running,
        "target_profit_rate": bot.target_profit_rate,
        "stop_loss_rate": bot.stop_loss_rate,
        "trade_mode": os.getenv("TRADE_MODE", "MOCK")
    }

@app.get("/api/health/kis")
def get_kis_health():
    global last_kis_health_check, last_kis_health_result
    now = time.time()
    # 15초 이내라면 최근 측정값(캐시)을 즉시 발송하여 KIS Rate Limit 봉쇄 방어
    if now - last_kis_health_check < 15:
        return last_kis_health_result
        
    try:
        if os.getenv("TRADE_MODE", "MOCK") != "REAL":
            last_kis_health_result = {"status": "OK", "message": "모의서버 연결됨"}
        else:
            import kis_balance
            token = kis_balance.get_access_token()
            if not token:
                last_kis_health_result = {"status": "ERROR", "message": "API 설정 필요"}
            else:
                bal = kis_balance.fetch_real_balance()
                if bal is not None:
                    last_kis_health_result = {"status": "OK", "message": "KIS 정상 통신"}
                else:
                    last_kis_health_result = {"status": "ERROR", "message": "서버 점검/지연"}
    except Exception as e:
        last_kis_health_result = {"status": "ERROR", "message": "통신 장애 발생"}
        
    last_kis_health_check = now
    return last_kis_health_result

@app.post("/api/deposit")
def deposit_funds(req: DepositRequest):
    new_balance = broker.deposit(req.amount)
    return {"message": "success", "new_balance": new_balance}

@app.post("/api/config")
def update_config(config: ConfigUpdate):
    bot.is_running = config.is_running
    bot.target_profit_rate = config.target_profit_rate
    bot.stop_loss_rate = config.stop_loss_rate
    return {"status": "ok", "message": "Bot config updated"}

@app.get("/api/bank-config")
def get_bank_config():
    return {
        "bank_name": os.getenv("LINK_BANK_NAME", "한국투자"),
        "account_num": os.getenv("LINK_BANK_ACCOUNT", ""),
        "amount": os.getenv("LINK_BANK_AMOUNT", "50000")
    }

@app.post("/api/bank-config")
def update_bank_config(req: BankConfigModel):
    env_file = find_dotenv()
    if not env_file:
        env_file = os.path.join(os.path.dirname(__file__), ".env")
        
    set_key(env_file, "LINK_BANK_NAME", req.bank_name)
    set_key(env_file, "LINK_BANK_ACCOUNT", req.account_num)
    set_key(env_file, "LINK_BANK_AMOUNT", req.amount)
    
    os.environ["LINK_BANK_NAME"] = req.bank_name
    os.environ["LINK_BANK_ACCOUNT"] = req.account_num
    os.environ["LINK_BANK_AMOUNT"] = req.amount
    
    return {"status": "ok", "message": "계좌 연동 정보가 성공적으로 업데이트되었습니다."}

class DiscordConfigModel(BaseModel):
    webhook_url: str

@app.get("/api/config/discord")
def get_discord_config():
    url = os.getenv("DISCORD_WEBHOOK_URL", "")
    return {"webhook_url": "연동 완료 (보안을 위해 숨김 처리)" if url else ""}

@app.post("/api/config/discord")
def update_discord_config(req: DiscordConfigModel):
    env_file = find_dotenv()
    if not env_file:
        env_file = os.path.join(os.path.dirname(__file__), ".env")
        
    set_key(env_file, "DISCORD_WEBHOOK_URL", req.webhook_url)
    os.environ["DISCORD_WEBHOOK_URL"] = req.webhook_url
    
    # 봇이 정상 연동을 증명하는 첫 테스트 메시지 발사
    if req.webhook_url:
        import database
        database.send_smartphone_alert("🔵 디스코드 웹훅 연동 완료", "성공적으로 푸시 알림망에 연동되었습니다! 이제부터 AI 봇의 투자 내역(매수/익절/손절)과 시스템 장애 경보가 여기로 발송됩니다.")
        
    return {"status": "ok", "message": "디스코드 웹훅이 성공적으로 연동되었습니다."}
    
@app.get("/api/kis-config")
def get_kis_config():
    # 보안상 실제 키값은 마스킹하여 내려줍니다(길이 기반 또는 유무 여부)
    apikey = os.getenv("KIS_API_KEY", "")
    secret = os.getenv("KIS_SECRET_KEY", "")
    account = os.getenv("KIS_ACCOUNT_NUM", "")
    
    return {
        "trade_mode": os.getenv("TRADE_MODE", "MOCK"),
        "has_api_key": bool(apikey),
        "has_secret_key": bool(secret),
        "has_account_num": bool(account)
    }

@app.get("/api/profit-summary")
def get_profit_summary():
    import database
    from scheduler import watchlist # 스케줄러에서 종목명 얻기 위해
    from mock_broker import broker
    
    db_summary = database.get_profit_summary()
    summary_dict = {item["symbol"]: {"trade_count": item["trade_count"], "total_profit": float(item["total_profit"])} for item in db_summary}
    idx_map = {item["symbol"]: item["name"] for item in watchlist}
    
    # 봇이 현재 보유 중인 종목들의 '실시간 평가손익(Unrealized Profit)'을 병합합니다.
    current_portfolio = broker.get_portfolio_summary()["positions"]
    for pos in current_portfolio:
        sym = pos["symbol"]
        unrealized_profit = pos["eval_amount"] - (pos["avg_price"] * pos["qty"])
        if sym in summary_dict:
            summary_dict[sym]["total_profit"] += unrealized_profit
            # 현재 굴러가고 있다면 트레이드 진행 중이므로 매매 횠수로 시각적 표현 유지
        else:
            summary_dict[sym] = {"trade_count": 0, "total_profit": unrealized_profit}

    merged_summary = []
    for sym, data in summary_dict.items():
        merged_summary.append({
            "symbol": sym,
            "name": idx_map.get(sym, sym),
            "trade_count": data["trade_count"],
            "total_profit": data["total_profit"]
        })
        
    # 손익금이 가장 큰 순서대로 내림차순 정렬
    merged_summary.sort(key=lambda x: x["total_profit"], reverse=True)
    return merged_summary

@app.post("/api/kis-config")
def update_kis_config(req: KisConfigModel):
    env_file = find_dotenv()
    if not env_file:
        env_file = os.path.join(os.path.dirname(__file__), ".env")
        
    # 빈 칸("")으로 들어오면 기존 것을 유지하고, 새 값이 입력되면 무조건 덮어씁니다.
    if req.api_key.strip():
        set_key(env_file, "KIS_API_KEY", req.api_key.strip())
        os.environ["KIS_API_KEY"] = req.api_key.strip()
        
    if req.secret_key.strip():
        set_key(env_file, "KIS_SECRET_KEY", req.secret_key.strip())
        os.environ["KIS_SECRET_KEY"] = req.secret_key.strip()
        
    if req.account_num.strip():
        set_key(env_file, "KIS_ACCOUNT_NUM", req.account_num.strip())
        os.environ["KIS_ACCOUNT_NUM"] = req.account_num.strip()
        
    # 모드 스위치는 언제나 덮어씁니다.
    set_key(env_file, "TRADE_MODE", req.trade_mode)
    os.environ["TRADE_MODE"] = req.trade_mode
    
    # kis_balance 모듈 내에도 캐싱된 전역변수가 있으면 반영 (안전장치)
    import kis_balance
    kis_balance.KIS_API_KEY = os.getenv("KIS_API_KEY", "")
    kis_balance.KIS_SECRET_KEY = os.getenv("KIS_SECRET_KEY", "")
    kis_balance.KIS_ACCOUNT_NUM = os.getenv("KIS_ACCOUNT_NUM", "")
    kis_balance._token = None # API 키가 바뀌었을 수 있으므로 즉각 토큰 초기화
    
    # kis_trading 모듈 동기화
    import kis_trading
    kis_trading.KIS_API_KEY = os.getenv("KIS_API_KEY", "")
    kis_trading.KIS_SECRET_KEY = os.getenv("KIS_SECRET_KEY", "")
    kis_trading.KIS_ACCOUNT_NUM = os.getenv("KIS_ACCOUNT_NUM", "")
    
    return {"status": "ok", "message": f"한국투자증권 API 통신설정({req.trade_mode}) 및 키가 안전하게 저장되었습니다."}

# For testing manual trades via UI if needed
class TradeRequest(BaseModel):
    symbol: str
    name: str = ""
    qty: int

@app.post("/api/buy")
def manual_buy(req: TradeRequest):
    success, msg = broker.buy(req.symbol, req.name, req.qty, "KR", "수동 매수")
    return {"success": success, "message": msg}

@app.post("/api/sell")
def manual_sell(req: TradeRequest):
    success, msg = broker.sell(req.symbol, req.qty, "수동 매도")
    return {"success": success, "message": msg}

class MemoRequest(BaseModel):
    memo_text: str

@app.get("/api/memo/{symbol}")
def get_memo_api(symbol: str):
    import database
    memo = database.get_memo(symbol)
    return {"symbol": symbol, "memo_text": memo}

@app.post("/api/memo/{symbol}")
def save_memo_api(symbol: str, req: MemoRequest):
    import database
    try:
        database.save_memo(symbol, req.memo_text)
        return {"success": True, "message": "복기 메모가 성공적으로 영구 저장되었습니다."}
    except Exception as e:
        return {"success": False, "message": str(e)}

# Frontend Static Hosting
frontend_dir = os.path.join(os.path.dirname(__file__), "../frontend")
# app.mount("/static", StaticFiles(directory=frontend_dir), name="static")

@app.get("/")
def serve_index():
    return FileResponse(os.path.join(frontend_dir, "index.html"))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
