import { Activity } from 'lucide-react';

function TradeLogs({ logs }) {
  return (
    <div className="glass-card">
      <h2 className="card-title">
        <Activity className="text-accent" />
        최근 매매 기록 (Log)
      </h2>
      
      <div className="log-list">
        {logs.length === 0 ? (
          <p className="text-muted text-center" style={{padding: '2rem'}}>거래 내역이 없습니다.</p>
        ) : (
          logs.map(log => {
            const isBuy = log.trade_type === 'BUY';
            const logClass = isBuy ? 'buy' : 'sell';
            const timeStr = new Date(log.timestamp).toLocaleTimeString();
            
            return (
              <div key={log.id} className={`log-item ${logClass}`}>
                <div style={{display: 'flex', justifyContent: 'space-between', marginBottom: '0.25rem'}}>
                  <span className="font-bold">[{timeStr}] {log.symbol} {log.trade_type}</span>
                  <span className={isBuy ? 'text-accent' : 'text-success'}>
                    {log.price.toLocaleString()}원 × {log.quantity}주
                  </span>
                </div>
                <div className="text-muted">
                  사유: {log.reason} 
                  {!isBuy && log.profit_loss !== 0 && (
                    <span className={log.profit_loss > 0 ? 'text-danger' : 'text-success'} style={{marginLeft: '0.5rem'}}>
                      (수익금: {log.profit_loss.toLocaleString()}원)
                    </span>
                  )}
                </div>
              </div>
            );
          })
        )}
      </div>
    </div>
  );
}

export default TradeLogs;
