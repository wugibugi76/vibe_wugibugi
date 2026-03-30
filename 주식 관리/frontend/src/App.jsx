import { useState, useEffect } from 'react';
import Dashboard from './components/Dashboard';
import AITradingConfig from './components/AITradingConfig';
import TradeLogs from './components/TradeLogs';

function App() {
  const [portfolio, setPortfolio] = useState(null);
  const [config, setConfig] = useState(null);
  const [logs, setLogs] = useState([]);

  const fetchData = async () => {
    try {
      const [portRes, confRes, logsRes] = await Promise.all([
        fetch('http://localhost:8000/api/portfolio'),
        fetch('http://localhost:8000/api/config'),
        fetch('http://localhost:8000/api/logs')
      ]);
      setPortfolio(await portRes.json());
      setConfig(await confRes.json());
      
      const logsData = await logsRes.json();
      setLogs(logsData.logs);
    } catch (error) {
      console.error("데이터 로드 실패:", error);
    }
  };

  useEffect(() => {
    fetchData();
    // 2초마다 갱신
    const interval = setInterval(fetchData, 2000);
    return () => clearInterval(interval);
  }, []);

  if (!portfolio || !config) return <div style={{padding: '2rem', color:'white'}}>Loading AI Trader Platform...</div>;

  return (
    <div className="app-container">
      <header className="header">
        <h1>AI-Trader Workspace</h1>
        <div className={`status-badge ${config.is_running ? 'status-active' : 'status-inactive'}`}>
          봇 상태: {config.is_running ? 'ON (감시중)' : 'OFF (매매중지)'}
        </div>
      </header>
      
      <div className="grid-layout">
        <div style={{display: 'flex', flexDirection: 'column', gap: '2rem'}}>
          <Dashboard portfolio={portfolio} />
          <TradeLogs logs={logs} />
        </div>
        <div>
          <AITradingConfig config={config} />
        </div>
      </div>
    </div>
  );
}

export default App;
