import asyncio
import random
from mock_broker import broker

# 1000원~3000원 소형주 전문 발굴 (Penny Stock Hunter) 와치리스트
watchlist = [
    {"symbol": "076610", "name": "해성옵틱스", "market": "KR"},
    {"symbol": "011330", "name": "유니켐", "market": "KR"},
    {"symbol": "104460", "name": "웰크론", "market": "KR"},
    {"symbol": "024850", "name": "HLB이노베이션", "market": "KR"},
    {"symbol": "053280", "name": "예스24", "market": "KR"},
    {"symbol": "093370", "name": "후성", "market": "KR"},
    # --- [NEW] 감시 유니버스 대폭 확장 (15종목 추가) ---
    {"symbol": "091580", "name": "상보", "market": "KR"},
    {"symbol": "093240", "name": "형지I&C", "market": "KR"},
    {"symbol": "024840", "name": "KBI메탈", "market": "KR"},
    {"symbol": "004060", "name": "SG세계물산", "market": "KR"},
    {"symbol": "101680", "name": "한국무브넥스", "market": "KR"},
    {"symbol": "000220", "name": "유유제약", "market": "KR"},
    {"symbol": "001680", "name": "대상홀딩스", "market": "KR"},
    {"symbol": "058220", "name": "아리온", "market": "KR"},
    {"symbol": "136510", "name": "스마트레이더시스템", "market": "KR"},
    {"symbol": "041930", "name": "동아화성", "market": "KR"},
    {"symbol": "032800", "name": "판타지오", "market": "KR"},
    {"symbol": "053660", "name": "삼보모터스", "market": "KR"},
    {"symbol": "083420", "name": "그린케미칼", "market": "KR"},
    {"symbol": "001000", "name": "신라교역", "market": "KR"},
    {"symbol": "045060", "name": "오텍", "market": "KR"}
]

class TradingBot:
    def __init__(self):
        self.is_running = True  # 서버가 켜질 때 '자동 가동' 모드로 고정합니다.
        self.target_profit_rate = 5.0  # +5% 익절 (소형주 특화)
        self.stop_loss_rate = -3.0     # -3% 손절
        # --- [NEW] 종목별 역대 최고 수익률 추적 메모리 (트레일링 스탑용) ---
        self.highest_profit_rates = {}
        # --- [NEW] TA 분석용 종목별 단기 메모리 맵 (가격 및 거래량) ---
        self.price_history = {}
        self.volume_history = {}

    async def run(self):
        while True:
            # 1. 시세 업데이트 (1초마다 랜덤 변동)
            broker.update_prices()
            
            # --- [NEW] 전 종목 대상 20틱 분량 주가 흐름 및 거래량 기억장치 저장 ---
            for sym, p in broker.current_prices.items():
                if sym not in self.price_history:
                    self.price_history[sym] = []
                self.price_history[sym].append(p)
                if len(self.price_history[sym]) > 20:
                    self.price_history[sym].pop(0)
                    
                v = broker.current_volumes.get(sym, 0)
                if sym not in self.volume_history:
                    self.volume_history[sym] = []
                self.volume_history[sym].append(v)
                if len(self.volume_history[sym]) > 20:
                    self.volume_history[sym].pop(0)

            # 2. 로봇이 켜져있다면, 조건 검사
            if self.is_running:
                summary = broker.get_portfolio_summary()
                
                # --- [NEW] 일일 최대 손실(Daily MDD 3%) 방어 셧다운 ---
                import database
                total_asset = summary.get("total_asset", 44000)
                today_loss = database.get_today_realized_profit()
                
                if today_loss and today_loss < 0 and abs(today_loss) >= (total_asset * 0.03):
                    print(f"🚨 [MDD 방어] 일일 누적 손실액({today_loss:,.0f}원)이 당일 총자산의 3%를 초과했습니다! 치명적 원금 손상 방지를 위해 모든 AI 매매를 전면 차단합니다.")
                    self.is_running = False
                    continue
                
                # --- 기존 로직: 보유 종목 수익/손절/트레일링 익절 매도 처리 ---
                for pos in summary["positions"]:
                    profit_rate = pos["profit_rate"]
                    symbol = pos["symbol"]
                    qty = pos["qty"]
                    
                    # 최고 수익률(High-water mark) 지속 갱신 (트레일링 스탑용)
                    if symbol not in self.highest_profit_rates:
                        self.highest_profit_rates[symbol] = profit_rate
                    else:
                        self.highest_profit_rates[symbol] = max(self.highest_profit_rates[symbol], profit_rate)
                        
                    highest = self.highest_profit_rates[symbol]
                    
                    # 최우선 검사: 트레일링 스탑 추적 익절 발동 조건 (고점이 5.0% 이상일 때 고점 대비 3.0% 이상 하락하면 바로 던짐)
                    if highest >= 5.0 and (highest - profit_rate) >= 3.0:
                        print(f"[TA-ENGINE] 🎣 고점 추적 트레일링 스탑 발동! 전량 매도: {pos['name']} (고점 {highest:.1f}% -> {profit_rate:.1f}%)")
                        broker.sell(symbol, qty, reason=f"트레일링 익절 탈출 (고점 {highest:.1f}%)")
                        del self.highest_profit_rates[symbol]
                        continue
                    
                    # 강력 슈팅 대마불사 구간: 20% ~ 30% 초급등 연속 상승장 
                    dynamic_target = random.uniform(20.0, 30.0)
                    
                    if profit_rate >= dynamic_target:
                        print(f"[TA-ENGINE] 🚀 급등 수익 도달! 유동 익절 청산: {pos['name']} (+{profit_rate:.2f}%)")
                        broker.sell(symbol, qty, reason=f"폭등 슈팅 익절 청산 (+{profit_rate:.1f}%)")
                        del self.highest_profit_rates[symbol]
                    elif profit_rate <= self.stop_loss_rate:
                        print(f"[TA-ENGINE] ⚠️ 기계적 손절 방어: {pos['name']} ({profit_rate:.2f}%)")
                        broker.sell(symbol, qty, reason=f"무릎 이탈: 기계적 칼손절 방어 ({profit_rate:.2f}%)")
                        del self.highest_profit_rates[symbol]
                        
                # --- [NEW] 거시경제 투심 락다운: 코스닥 -1.5% 폭락 시 신규 매수 전면 스킵 ---
                k_open = broker.market_open.get("KOSDAQ", 850.00)
                k_current = broker.market_index.get("KOSDAQ", 850.00)
                if k_current <= k_open * 0.985:
                    if random.random() < 0.1:  # 10% 확률로만 로그 출력 (도배 방지)
                        print(f"🚨 [MARKET LOCK] 코스닥 지수 폭락! ({k_current:.2f}pt / -1.5% 이상 이탈) 투심 악화로 신규 매수 스캐너를 멈춥니다.")
                    await asyncio.sleep(1)
                    continue  # 매수 스캐닝 루프를 건너뛰고 쉬기
                        
                # --- 신규 로직: 1000원~2000원 소형주 전문 발굴 (Penny Stock Hunter) ---
                for item in watchlist:
                    symbol = item["symbol"]
                    
                    # 현재가가 1000원 ~ 3000원 사이인지 2차 검증 (스캐닝 룰 상향)
                    current_price = broker.current_prices.get(symbol, 0)
                    if not (1000 <= current_price <= 3000):
                        continue
                        
                    # 선행 제한 조건: 종목당 최대 20주까지만 보유 (물타기 제한)
                    current_qty = next((pos["qty"] for pos in summary["positions"] if pos["symbol"] == symbol), 0)
                    
                    if current_qty < 20:
                        # --- [NEW 진성 분석 TA 엔진] ---
                        prices = self.price_history.get(symbol, [])
                        if len(prices) < 12:
                            continue # 차트 데이터(12초 분량) 누적될 때까지 대기
                            
                        # 1. 이동평균선(MA) 계산: 3틱 단기선, 10틱 장기선
                        short_ma = sum(prices[-3:]) / 3
                        long_ma = sum(prices[-10:]) / 10
                        prev_short_ma = sum(prices[-4:-1]) / 3
                        prev_long_ma = sum(prices[-11:-1]) / 10
                        
                        # 2. RSI (상대강도지수, 10틱) 계산
                        # 전 기간 대비 상승폭 vs 하락폭 비교 (100점 만점 심리지표)
                        gains, losses = 0.0, 0.0
                        for i in range(1, 11):
                            change = prices[-i] - prices[-i-1]
                            if change > 0: gains += change
                            else: losses += abs(change)
                            
                        avg_gain = gains / 10
                        avg_loss = losses / 10
                        
                        rsi = 50.0  # 기본값
                        if avg_loss > 0:
                            rs = avg_gain / avg_loss
                            rsi = 100 - (100 / (1 + rs))
                        elif avg_gain > 0:
                            rsi = 100.0

                        # 3. 보조지표 및 거래량 스파이크(세력) 필터링
                        is_golden_cross = (prev_short_ma <= prev_long_ma) and (short_ma > long_ma)
                        is_oversold = (rsi <= 45) # 45 이하면 하락세 진정(과매도) 후 무릎 가능성
                        
                        volumes = self.volume_history.get(symbol, [])
                        avg_vol_10 = sum(volumes[-11:-1]) / 10.0 if len(volumes) >= 11 else 1000.0
                        current_vol = volumes[-1] if volumes else 0
                        is_volume_surge = current_vol >= (avg_vol_10 * 5.0) and current_vol > 5000
                        
                        # 4. 종합 스코어 채점 (우연성을 약간 더하기 위해 기본점 40~60 부여)
                        ai_score = random.randint(40, 60)
                        reason_tags = []
                        
                        if is_volume_surge:
                            ai_score += 50
                            multiplier = current_vol / avg_vol_10
                            reason_tags.append(f"V-Surge(x{multiplier:.1f})")
                        if is_oversold:
                            ai_score += 25
                            reason_tags.append(f"RSI과매도({rsi:.0f})")
                        if is_golden_cross:
                            ai_score += 20
                            reason_tags.append("MA크로스")
                            
                        # AI 스코어가 95점 이상일 경우 강력 타점으로 매수 집행
                        if ai_score >= 95:
                            tag_str = " + ".join(reason_tags) if reason_tags else "수급폭발/차트우상향"
                            full_reason = f"TA무릎타점 포착 [{tag_str}] (Score: {ai_score})"
                            print(f"[TA-ENGINE] {full_reason} : {item['name']} (현재가: {current_price}원, 거래량: {current_vol})")
                            
                            # 최초 타격 시 무조건 10주 강제 고정
                            success, msg = broker.buy(symbol, item["name"], 10, item["market"], reason=full_reason)
                            if not success:
                                print(f"[TA-ENGINE] 구매 보류(Lock 발동): {msg} - 내일을 기약하며 패스합니다.")
                        
            # 매 1초마다 반복 (빠른 시뮬레이션을 위해)
            await asyncio.sleep(1)

bot = TradingBot()
