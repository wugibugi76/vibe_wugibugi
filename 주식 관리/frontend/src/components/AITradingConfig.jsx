import { useState, useEffect } from 'react';
import { Settings, Play, Square } from 'lucide-react';

function AITradingConfig({ config }) {
  const [profit, setProfit] = useState(config.target_profit_rate);
  const [loss, setLoss] = useState(config.stop_loss_rate);

  useEffect(() => {
    setProfit(config.target_profit_rate);
    setLoss(config.stop_loss_rate);
  }, [config]);

  const updateBot = async (isRunning) => {
    try {
      await fetch('http://localhost:8000/api/config', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          is_running: isRunning,
          target_profit_rate: parseFloat(profit),
          stop_loss_rate: parseFloat(loss)
        })
      });
    } catch (e) {
      alert("설정 업데이트 실패");
    }
  };

  const saveSettings = () => {
    updateBot(config.is_running);
    alert("AI 매매 전략이 저장되었습니다.");
  };

  const toggleBot = () => {
    updateBot(!config.is_running);
  };

  return (
    <div className="glass-card">
      <h2 className="card-title">
        <Settings className="text-accent" />
        AI 매매 로봇 설정
      </h2>
      
      <div style={{marginBottom: '2rem'}}>
        {config.is_running ? (
          <button className="btn btn-danger" onClick={toggleBot} style={{display:'flex', justifyContent:'center', gap:'0.5rem', alignItems:'center'}}>
            <Square size={20} /> 자동매매 중지하기
          </button>
        ) : (
          <button className="btn" onClick={toggleBot} style={{background: 'var(--success)', display:'flex', justifyContent:'center', gap:'0.5rem', alignItems:'center'}}>
            <Play size={20} /> 자동매매 시작하기
          </button>
        )}
      </div>
      
      <div style={{ opacity: config.is_running ? 0.6 : 1, transition: 'opacity 0.2s', pointerEvents: config.is_running ? 'none' : 'auto' }}>
        <p className="text-muted" style={{fontSize: '0.85rem', marginBottom: '1.5rem'}}>
          * 자동매매 로봇이 실행 중일 때는 설정을 변경할 수 없습니다.
        </p>
        
        <div className="form-group">
          <label>목표 익절 라인 (%)</label>
          <input 
            type="number" 
            step="0.1"
            value={profit} 
            onChange={(e) => setProfit(e.target.value)} 
          />
        </div>
        
        <div className="form-group">
          <label>강제 손절 라인 (%)</label>
          <input 
            type="number" 
            step="0.1"
            value={loss} 
            onChange={(e) => setLoss(e.target.value)} 
          />
        </div>
        
        <button className="btn" onClick={saveSettings} style={{marginTop: '1rem'}}>
          전략 저장
        </button>
      </div>
    </div>
  );
}

export default AITradingConfig;
