import React from 'react';
import { Wallet, LogOut, Terminal, Loader2 } from 'lucide-react';

interface HeaderProps {
  wallet: string | null;
  onConnect: () => void;
  onLogout: () => void;
  isConnecting: boolean;
}

const Header: React.FC<HeaderProps> = ({ wallet, onConnect, onLogout, isConnecting }) => {
  return (
    <header className="glass" style={{ 
      margin: '24px 24px 0 24px', 
      padding: '16px 32px', 
      display: 'flex', 
      justifyContent: 'space-between', 
      alignItems: 'center',
      borderBottom: '1px solid var(--border-glass)'
    }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
        <div style={{ 
          background: 'linear-gradient(135deg, var(--accent-primary), var(--accent-secondary))',
          padding: '8px',
          borderRadius: '8px',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center'
        }}>
          <Terminal size={24} color="#000" />
        </div>
        <h1 className="gradient-text" style={{ fontSize: '24px', fontWeight: 700, letterSpacing: '-0.5px' }}>
          Alpha Agent
        </h1>
      </div>

      <div style={{ display: 'flex', alignItems: 'center', gap: '20px' }}>
        {wallet ? (
          <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
            <div className="glass" style={{ padding: '8px 16px', fontSize: '14px', color: 'var(--accent-primary)', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <div style={{ width: 8, height: 8, borderRadius: '50%', background: 'var(--accent-primary)', boxShadow: '0 0 10px var(--accent-primary)' }} />
              Active Session: {wallet.slice(0, 6)}...{wallet.slice(-4)}
            </div>
            <button 
              onClick={onLogout}
              className="glass-interactive"
              style={{ padding: '8px', borderRadius: '8px', color: 'var(--danger)' }}
              title="Logout"
            >
              <LogOut size={20} />
            </button>
          </div>
        ) : (
          <button 
            onClick={onConnect}
            disabled={isConnecting}
            className="glass-interactive"
            style={{ 
              padding: '10px 24px', 
              borderRadius: '8px', 
              display: 'flex', 
              alignItems: 'center', 
              gap: '10px',
              backgroundColor: 'rgba(255, 255, 255, 0.05)',
              border: '1px solid var(--accent-primary)',
              color: 'var(--accent-primary)',
              fontWeight: 600,
              opacity: isConnecting ? 0.6 : 1,
              cursor: isConnecting ? 'not-allowed' : 'pointer'
            }}
          >
            {isConnecting ? (
              <>
                <Loader2 size={18} className="animate-spin" />
                Authorizing...
              </>
            ) : (
              <>
                <Wallet size={18} />
                Connect Wallet
              </>
            )}
          </button>
        )}
      </div>
    </header>
  );
};

export default Header;
