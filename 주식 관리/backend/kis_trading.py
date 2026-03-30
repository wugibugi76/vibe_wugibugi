import requests
from kis_balance import get_access_token, DOMAIN, KIS_API_KEY, KIS_SECRET_KEY, KIS_ACCOUNT_NUM

def place_order(symbol: str, qty: int, is_buy: bool) -> tuple[bool, str]:
    """
    한국투자증권 실전 주식주문(현금) API를 호출합니다.
    시장가(01)로 지정된 종목(symbol)을 수량(qty)만큼 매수/매도합니다.
    """
    if not KIS_API_KEY or not KIS_ACCOUNT_NUM:
        return False, "KIS API 키 혹은 계좌번호가 환경변수에 없습니다."
        
    token = get_access_token()
    if not token:
        return False, "KIS API 액세스 토큰 발급/조회 에러"

    # 주식 현금매수/매도 API 엔드포인트
    url = f"{DOMAIN}/uapi/domestic-stock/v1/trading/order-cash"
    
    # 위탁계좌번호 파싱 (앞 8자리, 뒤 2자리)
    acc_no = KIS_ACCOUNT_NUM.replace("-", "")
    if len(acc_no) < 8:
        return False, "계좌번호 길이가 너무 짧습니다."
        
    cano = acc_no[:8]
    acnt_prdt_cd = acc_no[8:] if len(acc_no) > 8 else "01"

    # 매수/매도 TR_ID 분기
    tr_id = "TTTC0802U" if is_buy else "TTTC0801U"
    
    headers = {
        "content-type": "application/json",
        "authorization": f"Bearer {token}",
        "appkey": KIS_API_KEY,
        "appsecret": KIS_SECRET_KEY,
        "tr_id": tr_id
    }
    
    # "01" = 시장가 (가격 지정 안 함)
    body = {
        "CANO": cano,
        "ACNT_PRDT_CD": acnt_prdt_cd,
        "PDNO": symbol,
        "ORD_DVSN": "01",
        "ORD_QTY": str(qty),
        "ORD_UNPR": "0" 
    }

    try:
        res = requests.post(url, headers=headers, json=body, timeout=5)
        # 200 OK라도 내부 에러/거절('rt_cd')이 있을 수 있으므로 체크
        if res.status_code == 200:
            data = res.json()
            rt_cd = data.get("rt_cd", "")
            msg1 = data.get("msg1", "")
            if rt_cd == "0":
                trade_type = "매수" if is_buy else "매도"
                return True, f"[실전 {trade_type} 접수완료] {msg1}"
            else:
                return False, f"[실전 주문거절] {msg1}"
        else:
            return False, f"[HTTP {res.status_code}] 네트워크 통신 에러"
    except Exception as e:
        return False, f"[예외 발생] {e}"
