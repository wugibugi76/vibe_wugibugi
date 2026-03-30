import { TrendingUp, Wallet, PieChart } from 'lucide-react';

function Dashboard({ portfolio }) {
  const { balance, total_eval, total_assets, positions } = portfolio;
  
  return (
    <div className="glass-card">
      <h2 className="card-title">
        <Wallet className="text-accent" />
        내 자산 현황 (총 {total_assets.toLocaleString()}원)
      </h2>
      
      <div className="asset-summary">
        <div className="asset-item">
          <span className="asset-label">가상 현금 잔고</span>
          <span className="text-xl font-bold">{balance.toLocaleString()} 원</span>
        </div>
        <div className="asset-item">
          <span className="asset-label">주식 평가액</span>
          <span className="text-xl font-bold">{total_eval.toLocaleString()} 원</span>
        </div>
        <div className="asset-item" style={{ textAlign: 'right' }}>
          <span className="asset-label">총 수익금</span>
          <span className={`text-xl font-bold ${total_assets - 10000000 >= 0 ? 'text-danger' : 'text-success'}`}>
            {(total_assets - 10000000).toLocaleString()} 원
          </span>
        </div>
      </div>
      
      <h3 className="card-title" style={{fontSize: '1.1rem', marginTop: '1rem'}}>
        <PieChart className="text-accent" />
        보유 종목
      </h3>
      
      <div className="portfolio-list">
        {positions.length === 0 ? (
          <p className="text-muted text-center" style={{padding: '2rem'}}>보유중인 종목이 없습니다.</p>
        ) : (
          positions.map(pos => (
            <div key={pos.symbol} className="portfolio-item">
              <div>
                <div className="font-bold">{pos.name} <span className="text-muted" style={{fontSize: '0.8rem'}}>{pos.symbol}</span></div>
                <div className="text-muted" style={{fontSize: '0.9rem'}}>{pos.qty}주 보유</div>
              </div>
              <div style={{ textAlign: 'right' }}>
                <div className="text-muted" style={{fontSize: '0.8rem'}}>현재가</div>
                <div className="font-bold">{pos.current_price.toLocaleString()}원</div>
              </div>
              <div style={{ textAlign: 'right' }}>
                <div className="text-muted" style={{fontSize: '0.8rem'}}>평단가</div>
                <div className="font-bold">{pos.avg_price.toLocaleString()}원</div>
              </div>
              <div style={{ textAlign: 'right' }}>
                <div className="text-muted" style={{fontSize: '0.8rem'}}>수익률</div>
                <div className={`font-bold ${pos.profit_rate >= 0 ? 'text-danger' : 'text-success'}`}>
                  {pos.profit_rate >= 0 ? '▲' : '▼'} {pos.profit_rate.toFixed(2)}%
                </div>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}

export default Dashboard;
