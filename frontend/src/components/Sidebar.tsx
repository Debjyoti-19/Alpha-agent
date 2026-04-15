import { MessageSquare, LayoutDashboard, Shield, Cpu } from 'lucide-react';

interface SidebarProps {
  activeTab: 'chat' | 'dashboard' | 'security';
  setActiveTab: (tab: 'chat' | 'dashboard' | 'security') => void;
  status: any;
}

const Sidebar: React.FC<SidebarProps> = ({ activeTab, setActiveTab, status }) => {
  const tabs = [
    { id: 'chat', label: 'Agent Console', icon: MessageSquare },
    { id: 'dashboard', label: 'Portfolio HUD', icon: LayoutDashboard },
    { id: 'security', label: 'OWS Safety', icon: Shield },
  ] as const;

  const currentVolume = status?.volume?.current || 0;
  const limitVolume = status?.volume?.limit || 5000;
  const volumePercent = Math.min((currentVolume / limitVolume) * 100, 100);

  return (
    <aside className="glass" style={{ width: '280px', display: 'flex', flexDirection: 'column', padding: '20px' }}>
      <div style={{ flex: 1, display: 'flex', flexDirection: 'column', gap: '8px' }}>
        <p style={{ fontSize: '12px', color: 'var(--text-dim)', fontWeight: 600, paddingLeft: '12px', marginBottom: '8px', textTransform: 'uppercase', letterSpacing: '1px' }}>
          Operations
        </p>
        
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className="glass-interactive"
            style={{
              padding: '12px 16px',
              borderRadius: '10px',
              display: 'flex',
              alignItems: 'center',
              gap: '12px',
              color: activeTab === tab.id ? 'var(--accent-primary)' : 'var(--text-dim)',
              backgroundColor: activeTab === tab.id ? 'rgba(255, 255, 255, 0.05)' : 'transparent',
              border: activeTab === tab.id ? '1px solid var(--border-glass)' : '1px solid transparent'
            }}
          >
            <tab.icon size={20} />
            <span style={{ fontWeight: 500 }}>{tab.label}</span>
          </button>
        ))}
      </div>

      {/* System Status Metrics */}
      <div style={{ marginTop: 'auto', paddingTop: '20px', borderTop: '1px solid var(--border-glass)' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '16px' }}>
            <Cpu size={16} color="var(--accent-primary)" />
            <span style={{ fontSize: '13px', fontWeight: 600 }}>Safety Engine Active</span>
        </div>

        <div style={{ position: 'relative', height: '4px', background: 'rgba(255,255,255,0.05)', borderRadius: '2px', marginBottom: '8px' }}>
            <div style={{ 
                position: 'absolute', 
                height: '100%', 
                width: `${volumePercent}%`, 
                background: 'linear-gradient(90deg, var(--accent-primary), var(--accent-secondary))',
                borderRadius: '2px',
                boxShadow: '0 0 10px var(--accent-primary)',
                transition: 'width 0.5s ease-out'
            }} />
        </div>
        <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '11px', color: 'var(--text-dim)' }}>
            <span>Daily Volume</span>
            <span style={{ color: 'var(--text-primary)' }}>${Math.floor(currentVolume)} / ${limitVolume}</span>
        </div>
      </div>
    </aside>
  );
};

export default Sidebar;
