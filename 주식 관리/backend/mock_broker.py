import random
import time
from typing import Dict, List
import database
from kis_balance import fetch_real_balance
from kis_trading import place_order
import os

class MockBroker:
    def __init__(self):
        # Initial State: 5만원 시드머니 중 일부를 기존 운용 종목 편입에 사용하고 잔여 현금 세팅
        self.balance = {"KRW": 25000.0} 
        
        # 보유 중인 종목(운용 중) 테스트를 위한 초기 편입 3종 세트
        self.portfolio: Dict[str, dict] = {
            "076610": {"symbol": "076610", "name": "해성옵틱스", "qty": 10, "avg_price": 1500.0, "market": "KR"},
            "011330": {"symbol": "011330", "name": "유니켐", "qty": 10, "avg_price": 1250.0, "market": "KR"},
            "104460": {"symbol": "104460", "name": "웰크론", "qty": 10, "avg_price": 1900.0, "market": "KR"}
        }
        
        # 1000원 ~ 3000원 대 국내 소형주 라인업 및 신규 확장 유니버스 시세 테이블
        self.current_prices = {
            "076610": 1500.0,
            "011330": 1250.0,
            "104460": 1900.0,
            "024850": 1650.0,
            "053280": 1150.0,
            "093370": 1380.0,
            # --- 추가 확장 종목 15종 현재가 설정 ---
            "091580": 1500.0, # 상보
            "093240": 1200.0, # 형지I&C
            "024840": 1400.0, # KBI메탈
            "004060": 1150.0, # SG세계물산
            "101680": 2800.0, # 한국무브넥스
            "000220": 2100.0, # 유유제약
            "001680": 2500.0, # 대상홀딩스
            "058220": 1300.0, # 아리온
            "136510": 2900.0, # 스마트레이더시스템
            "041930": 2200.0, # 동아화성
            "032800": 1050.0, # 판타지오
            "053660": 2050.0, # 삼보모터스
            "083420": 2700.0, # 그린케미칼
            "001000": 2600.0, # 신라교역
            "045060": 1850.0  # 오텍
        }
        
        # --- [NEW] 종목별 모의 실시간 거래량 테이블 ---
        self.current_volumes = {sym: random.randint(1000, 5000) for sym in self.current_prices.keys()}
        
        # --- [NEW] 코스닥 지수 모의 변수 (시가 보존용, 변동용) ---
        self.market_open = {"KOSDAQ": 850.00}
        self.market_index = {"KOSDAQ": 850.00}
        
    def update_prices(self):
        """Randomly fluctuate prices between -3% to +3% (소형주 변동성 확대)"""
        # 1. 코스닥 지수 실시간 변동 (-0.5% ~ +0.5%)
        kosdaq_change = random.uniform(-0.005, 0.005)
        self.market_index["KOSDAQ"] = round(self.market_index["KOSDAQ"] * (1 + kosdaq_change), 2)
        
        for sym, price in self.current_prices.items():
            # 가격 변동
            change_percent = random.uniform(-0.03, 0.03)
            new_price = price * (1 + change_percent)
            self.current_prices[sym] = round(new_price, 0)
            
            # 2. 거래량 무작위 발생 파이프라인
            if random.random() < 0.05:
                # 5% 확률의 초극강 세력 매집 스파이크 (기본치 대비 500~1000% 폭발)
                self.current_volumes[sym] = random.randint(30000, 100000)
            else:
                self.current_volumes[sym] = random.randint(1000, 5000)
            
    def get_portfolio_summary(self):
        total_eval_krw = 0.0
        positions = []
        
        for sym, pos in self.portfolio.items():
            current_price = self.current_prices.get(sym, pos["avg_price"])
            eval_amount = pos["qty"] * current_price
            profit_rate = (current_price - pos["avg_price"]) / pos["avg_price"] * 100 if pos["avg_price"] > 0 else 0
            
            total_eval_krw += eval_amount
                
            positions.append({
                "symbol": sym,
                "name": pos["name"],
                "qty": pos["qty"],
                "avg_price": pos["avg_price"],
                "current_price": current_price,
                "profit_rate": profit_rate,
                "eval_amount": eval_amount,
                "market": pos["market"]
            })
            
        real_bal = fetch_real_balance()
        if real_bal is not None:
             # 실제 API 키가 연동되어 잔고를 불러오면 실시간 잔고로 덮어쓰기
             self.balance["KRW"] = real_bal
             
        # Total Assets converted to KRW
        total_assets_krw = self.balance["KRW"] + total_eval_krw
        
        # 10만원 미만 시 자금 부족 판단 플래그
        is_fund_low = self.balance["KRW"] < 100000.0
        
        import os
        bank = os.getenv("LINK_BANK_NAME", "한국투자")
        acc = os.getenv("LINK_BANK_ACCOUNT", "12345678")
        amt = os.getenv("LINK_BANK_AMOUNT", "1000000")
        deposit_link = f"supertoss://send?bank={bank}&account={acc}&amount={amt}"
        
        return {
            "balance_krw": self.balance["KRW"],
            "total_eval_krw": total_eval_krw,
            "total_assets_krw": total_assets_krw,
            "positions": positions,
            "is_fund_low": is_fund_low,
            "deposit_link": deposit_link
        }

    def deposit(self, amount: float):
        self.balance["KRW"] += amount
        return self.balance["KRW"]

    def buy(self, symbol: str, name: str, qty: int, market: str, reason: str = "수동 매수"):
        # [신규] 일일 20개 신규 종목 락 적용 (단, 기존 보유 중인 운용 종목은 매수 무제한 패스)
        if symbol not in self.portfolio:
            today_symbols = database.get_today_distinct_buy_count()
            if today_symbols >= 20:
                return False, f"일일 신규 편입 한도(20종목) 초과 차단 (현재 {today_symbols}개 편입)"

        price = self.current_prices.get(symbol)
        if not price:
            return False, "알 수 없는 종목"
        
        # [안전장치] 실전 모드 확인 및 20주 강제 제한
        trade_mode = os.getenv("TRADE_MODE", "MOCK")
        if trade_mode == "REAL":
            qty = 20 # 무조건 최초 테스트 20주 강제 매수
            success, msg = place_order(symbol, qty, is_buy=True)
            if not success:
                return False, f"실전 매수 실패: {msg}"
            reason = f"[REAL] {reason} ({msg})"
        else:
            reason = f"[MOCK] {reason}"
            
        cost = price * qty
        currency = "KRW"
        
        if self.balance[currency] < cost:
            return False, f"잔고 부족 ({currency})"
            
        self.balance[currency] -= cost
        
        if symbol in self.portfolio:
            pos = self.portfolio[symbol]
            new_qty = pos["qty"] + qty
            new_avg = ((pos["qty"] * pos["avg_price"]) + cost) / new_qty
            pos["qty"] = new_qty
            pos["avg_price"] = new_avg
        else:
            self.portfolio[symbol] = {
                "symbol": symbol,
                "name": name,
                "qty": qty,
                "avg_price": price,
                "market": market
            }
            
        database.add_trade_log(symbol, "BUY", price, qty, 0.0, reason)
        return True, "매수 성공"

    def sell(self, symbol: str, qty: int, reason: str = "수동 매도"):
        price = self.current_prices.get(symbol)
        if not price:
            return False, "알 수 없는 종목"
            
        if symbol not in self.portfolio or self.portfolio[symbol]["qty"] < qty:
            return False, "수량 부족"
            
        # [안전장치] 실전 모드 확인 및 최대 10주 매도 제한 (잔여 수량 허용)
        trade_mode = os.getenv("TRADE_MODE", "MOCK")
        if trade_mode == "REAL":
            if qty > 10:
                qty = 10 # 10주 제한
            success, msg = place_order(symbol, qty, is_buy=False)
            if not success:
                return False, f"실전 매도 실패: {msg}"
            reason = f"[REAL] {reason} ({msg})"
        else:
            reason = f"[MOCK] {reason}"
            
        pos = self.portfolio[symbol]
        currency = "KRW"
        
        revenue = price * qty
        avg_price = pos["avg_price"]
        profit = (price - avg_price) * qty
        
        self.balance[currency] += revenue
        pos["qty"] -= qty
        
        if pos["qty"] == 0:
            del self.portfolio[symbol]
            
        database.add_trade_log(symbol, "SELL", price, qty, profit, reason)
        return True, f"매도 성공 (수익: {profit:,.0f}원)"

broker = MockBroker()
