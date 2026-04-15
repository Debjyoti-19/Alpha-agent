import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Shield, LayoutDashboard, Activity, Wallet, AlertCircle } from 'lucide-react';
import axios from 'axios';

// Component Imports (Placeholder structure for now)
import Header from './components/Header';
import Sidebar from './components/Sidebar';
import ChatTerminal from './components/ChatTerminal';

declare global {
  interface Window {
    solana: any;
  }
}

const API_BASE = 'http://localhost:3001/api';

const App = () => {
  const [token, setToken] = useState<string | null>(localStorage.getItem('agent_token'));
  const [activeTab, setActiveTab] = useState<'chat' | 'dashboard' | 'security'>('chat');
  const [wallet, setWallet] = useState<string | null>(localStorage.getItem('agent_wallet'));
  const [status, setStatus] = useState<any>(null);
  const [logs, setLogs] = useState<any[]>([]);
  const [isConnecting, setIsConnecting] = useState(false);

  const connectPhantom = async () => {
    if ("solana" in window) {
      setIsConnecting(true);
      try {
        const provider = window.solana;
        if (provider.isPhantom) {
          const resp = await provider.connect();
          const publicKey = resp.publicKey.toString();
          console.log("Connected to Phantom:", publicKey);
          await handleLogin(publicKey);
        }
      } catch (err: any) {
        console.error("Phantom Connection Error:", err);
        alert(err.message || "Failed to connect to Phantom");
      } finally {
        setIsConnecting(false);
      }
    } else {
      alert("Phantom Wallet not found. Please install the extension.");
      (window as any).open("https://phantom.app/", "_blank");
    }
  };

  const handleLogin = async (address: string) => {
    try {
      const res = await axios.post(`${API_BASE}/auth/login`, { walletAddress: address });
      const { token: newToken } = res.data;
      setToken(newToken);
      setWallet(address);
      localStorage.setItem('agent_token', newToken);
      localStorage.setItem('agent_wallet', address);
    } catch (err) {
      console.error('Login failed', err);
    }
  };

  const fetchStatus = async () => {
    if (!token) return;
    try {
      const res = await axios.get(`${API_BASE}/agent/status`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      if (res.data.success) {
        setStatus(res.data);
      }
    } catch (err) {
      console.error('Status fetch failed', err);
    }
  };

  const fetchLogs = async () => {
    if (!token) return;
    try {
      const res = await axios.get(`${API_BASE}/agent/audit`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      if (res.data.success) {
        setLogs(res.data.logs);
      }
    } catch (err) {
      console.error('Audit fetch failed', err);
    }
  };

  useEffect(() => {
    if (token) {
      fetchStatus();
      fetchLogs();
      const interval = setInterval(() => {
        fetchStatus();
        fetchLogs();
      }, 30000); 
      return () => clearInterval(interval);
    }
  }, [token]);

  const handleLogout = () => {
    if ("solana" in window) {
      window.solana.disconnect();
    }
    setToken(null);
    setWallet(null);
    localStorage.removeItem('agent_token');
    localStorage.removeItem('agent_wallet');
  };

  return (
    <div className="app-container" style={{ 
      minHeight: '100vh', 
      display: 'flex', 
      flexDirection: 'column',
      background: 'radial-gradient(circle at top right, #0a192f 0%, #04080f 100%)' 
    }}>
      <Header 
        wallet={wallet} 
        onConnect={connectPhantom} 
        onLogout={handleLogout} 
        isConnecting={isConnecting}
      />
      
      <main style={{ 
        flex: 1, 
        display: 'flex', 
        padding: '24px', 
        gap: '24px', 
        overflow: 'hidden' 
      }}>
        <Sidebar activeTab={activeTab} setActiveTab={setActiveTab} status={status} />
        
        <div style={{ flex: 1, position: 'relative' }}>
          <AnimatePresence mode="wait">
            {activeTab === 'chat' && (
              <motion.div
                key="chat"
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -20 }}
                transition={{ duration: 0.3 }}
                style={{ height: '100%' }}
              >
                <ChatTerminal token={token} />
              </motion.div>
            )}
            
            {activeTab === 'dashboard' && (
               <motion.div
                  key="dashboard"
                  className="glass"
                  initial={{ opacity: 0, scale: 0.95 }}
                  animate={{ opacity: 1, scale: 1 }}
                  style={{ height: '100%', padding: '40px', overflowY: 'auto' }}
               >
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '40px' }}>
                    <div style={{ textAlign: 'left' }}>
                      <h2 style={{ fontSize: '32px', fontWeight: 700 }}>Portfolio HUD</h2>
                      <p style={{ color: 'var(--text-dim)' }}>Live performance and account health</p>
                    </div>
                    <div className="glass" style={{ padding: '20px 32px', textAlign: 'right' }}>
                      <div style={{ fontSize: '12px', color: 'var(--accent-primary)', textTransform: 'uppercase', letterSpacing: '1px' }}>Total Equity</div>
                      <div style={{ fontSize: '36px', fontWeight: 800 }}>${status?.balance?.account_equity || '0.00'}</div>
                    </div>
                  </div>

                  <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '24px' }}>
                    <div className="glass" style={{ padding: '24px', textAlign: 'left' }}>
                      <h3 style={{ fontSize: '18px', marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '10px' }}>
                        <Activity size={20} color="var(--accent-primary)" />
                        Active Postions
                      </h3>
                      {status?.positions?.length > 0 ? (
                        status.positions.map((pos: any, idx: number) => (
                          <div key={idx} style={{ padding: '12px', borderRadius: '8px', background: 'rgba(255,255,255,0.03)', marginBottom: '8px', display: 'flex', justifyContent: 'space-between' }}>
                            <div>
                               <div style={{ fontWeight: 600 }}>{pos.market}</div>
                               <div style={{ fontSize: '12px', color: 'var(--text-dim)' }}>Size: {pos.size}</div>
                            </div>
                            <div style={{ textAlign: 'right' }}>
                               <div style={{ color: 'var(--success)', fontWeight: 600 }}>LONG</div>
                               <div style={{ fontSize: '12px' }}>Liq: ${pos.liquidation_price}</div>
                            </div>
                          </div>
                        ))
                      ) : (
                        <div style={{ padding: '40px', textAlign: 'center', opacity: 0.3 }}>
                          <LayoutDashboard size={48} style={{ margin: '0 auto 12px' }} />
                          <p>No active positions found</p>
                        </div>
                      )}
                    </div>

                    <div className="glass" style={{ padding: '24px', textAlign: 'left' }}>
                        <h3 style={{ fontSize: '18px', marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '10px' }}>
                          <Wallet size={20} color="var(--accent-primary)" />
                          Asset Allocation
                        </h3>
                        <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                           <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                              <span style={{ color: 'var(--text-dim)' }}>Available to Spend</span>
                              <span style={{ fontWeight: 600 }}>${status?.balance?.available_to_spend || '0.00'}</span>
                           </div>
                           <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                              <span style={{ color: 'var(--text-dim)' }}>Margin Used</span>
                              <span style={{ fontWeight: 600 }}>${status?.balance?.total_margin_used || '0.00'}</span>
                           </div>
                        </div>
                    </div>
                  </div>
               </motion.div>
            )}

            {activeTab === 'security' && (
               <motion.div
                  key="security"
                  className="glass"
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  style={{ height: '100%', padding: '40px', overflowY: 'auto' }}
               >
                  <div style={{ display: 'flex', alignItems: 'center', gap: '16px', marginBottom: '32px' }}>
                    <Shield size={40} color="var(--danger)" />
                    <div>
                      <h2 style={{ fontSize: '24px', fontWeight: 700 }}>Security Audit Trail</h2>
                      <p style={{ color: 'var(--text-dim)', fontSize: '14px' }}>Deterministic OWS Policy Rejections (Last 20 Events)</p>
                    </div>
                  </div>

                  <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                    {logs.length > 0 ? (
                      logs.map((log: any, idx: number) => (
                        <div key={idx} className="glass" style={{ padding: '16px 24px', display: 'flex', justifyContent: 'space-between', alignItems: 'center', backgroundColor: 'rgba(239, 68, 68, 0.05)', border: '1px solid rgba(239, 68, 68, 0.2)' }}>
                           <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
                              <AlertCircle size={20} color="var(--danger)" />
                              <div>
                                <div style={{ fontSize: '11px', color: 'var(--text-dim)', textTransform: 'uppercase' }}>{log.timestamp}</div>
                                <div style={{ fontWeight: 600 }}>Policy Violation: {log.blocked_asset || 'Account Rule'}</div>
                              </div>
                           </div>
                           <div style={{ textAlign: 'right', fontSize: '14px', color: '#ffb3b3' }}>
                              Reason: {log.reason}
                           </div>
                        </div>
                      ))
                    ) : (
                      <div style={{ padding: '60px', textAlign: 'center', opacity: 0.3 }}>
                        <Shield size={64} style={{ margin: '0 auto 20px' }} />
                        <p>No safety violations detected. System fully compliant.</p>
                      </div>
                    )}
                  </div>
               </motion.div>
            )}
          </AnimatePresence>
        </div>
      </main>
      {/* Floating AlertStrip for Watchtower/OWS Feedback */}
      <div style={{
          position: 'fixed',
          bottom: '24px',
          left: '50%',
          transform: 'translateX(-50%)',
          zIndex: 100,
          display: 'flex',
          gap: '12px'
      }}>
        <motion.div 
           initial={{ y: 50, opacity: 0 }}
           animate={{ y: 0, opacity: 1 }}
           className="glass" 
           style={{ 
              padding: '10px 24px', 
              display: 'flex', 
              alignItems: 'center', 
              gap: '12px',
              border: '1px solid var(--accent-primary)',
              boxShadow: '0 0 20px rgba(34, 211, 238, 0.2)'
           }}
        >
          <div style={{ width: 8, height: 8, borderRadius: '50%', background: 'var(--accent-primary)', animation: 'pulse 2s infinite' }} />
          <span style={{ fontSize: '12px', fontWeight: 600, letterSpacing: '0.5px' }}>
            WATCHTOWER: <span style={{ color: 'var(--text-dim)' }}>monitoring sol-usdc mark price...</span>
          </span>
        </motion.div>

        {status?.volume?.current > 0 && (
          <motion.div 
            initial={{ y: 50, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            className="glass" 
            style={{ 
                padding: '10px 24px', 
                display: 'flex', 
                alignItems: 'center', 
                gap: '12px',
                border: '1px solid var(--success)',
            }}
          >
            <Shield size={14} color="var(--success)" />
            <span style={{ fontSize: '12px', fontWeight: 600 }}>
              OWS: <span style={{ color: 'var(--text-dim)' }}>policy checks active (volume tracked)</span>
            </span>
          </motion.div>
        )}
      </div>
    </div>
  );
};

export default App;
