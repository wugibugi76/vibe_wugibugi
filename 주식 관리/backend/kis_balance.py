import os
import time
import requests
from dotenv import load_dotenv

load_dotenv()

KIS_API_KEY = os.getenv("KIS_API_KEY", "")
KIS_SECRET_KEY = os.getenv("KIS_SECRET_KEY", "")
KIS_ACCOUNT_NUM = os.getenv("KIS_ACCOUNT_NUM", "")

DOMAIN = "https://openapi.koreainvestment.com:9443"  # 실전도메인 (모의투자의 경우 포트가 다를 수 있음)

_token = None
_token_expired_at = 0

def get_access_token():
    global _token, _token_expired_at
    now = time.time()
    
    # 토큰이 유효하면 재사용
    if _token and now < _token_expired_at:
        return _token

    if not KIS_API_KEY or not KIS_SECRET_KEY:
        return None

    url = f"{DOMAIN}/oauth2/tokenP"
    body = {
        "grant_type": "client_credentials",
        "appkey": KIS_API_KEY,
        "appsecret": KIS_SECRET_KEY
    }
    
    try:
        res = requests.post(url, json=body, timeout=5)
        res.raise_for_status()
        data = res.json()
        _token = data.get("access_token")
        expires_in = int(data.get("expires_in", 86400))
        # 만료 시간(초)을 현재시간에 더함 (안정성을 위해 1시간 여유)
        _token_expired_at = now + expires_in - 3600 
        return _token
    except Exception as e:
        print(f"[KIS API] 토큰 발급 에러: {e}")
        return None

def fetch_real_balance():
    """
    한국투자증권 예수금(가능금액) 조회 API를 호출합니다.
    (키가 없거나 오류가 발생하면 False 처리)
    """
    if not KIS_API_KEY or not KIS_ACCOUNT_NUM:
        return None

    token = get_access_token()
    if not token:
        return None

    # 주식잔고조회(실전 API. VTR인 경우 모의)
    # tr_id: TTTC8434R (주식 잔고조회), CTAC4030R (예수금조회-위탁)
    # 여기서는 예수금조회를 사용합니다.
    url = f"{DOMAIN}/uapi/domestic-stock/v1/trading/inquire-psbl-order"
    
    # 위탁계좌번호 파싱 (앞 8자리, 뒤 2자리)
    acc_no = KIS_ACCOUNT_NUM.replace("-", "")
    if len(acc_no) < 8:
        return None
        
    cano = acc_no[:8]
    acnt_prdt_cd = acc_no[8:] if len(acc_no) > 8 else "01"

    headers = {
        "content-type": "application/json",
        "authorization": f"Bearer {token}",
        "appkey": KIS_API_KEY,
        "appsecret": KIS_SECRET_KEY,
        "tr_id": "TTTC8908R" # 주식매수가능금액조회
    }
    
    params = {
        "CANO": cano,
        "ACNT_PRDT_CD": acnt_prdt_cd,
        "PDNO": "",
        "ORD_UNPR": "",
        "ORD_DVSN": "00",
        "CMA_EVLU_AMT_ICLD_YN": "N",
        "OVRS_ICLD_YN": "N"
    }

    try:
        res = requests.get(url, headers=headers, params=params, timeout=5)
        if res.status_code == 200:
            data = res.json()
            # output 객체 내부의 'ord_psbl_cash' (주문가능현금) 추출
            if "output" in data and "ord_psbl_cash" in data["output"]:
                return float(data["output"]["ord_psbl_cash"])
    except Exception as e:
        print(f"[KIS API] 잔고 조회 실패: {e}")
    
    return None
