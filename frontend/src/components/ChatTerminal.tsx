import { useState, useRef, useEffect } from 'react';
import { Send, User, Bot, Sparkles, CheckCircle, Activity } from 'lucide-react';
import axios from 'axios';
import { motion, AnimatePresence } from 'framer-motion';

interface Message {
  id: string;
  role: 'user' | 'assistant';
  text: string;
  strategy?: any;
  timestamp: string;
}

const ChatTerminal = ({ token }: { token: string | null }) => {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      role: 'assistant',
      text: 'Alpha Agent initialized. Ready to trade SOL, BTC, or ETH with 2% institutional risk management. What is our objective?',
      timestamp: new Date().toLocaleTimeString()
    }
  ]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [activeStrategy, setActiveStrategy] = useState<any>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(scrollToBottom, [messages]);

  const handleSend = async () => {
    if (!input.trim() || !token) return;

    const userMsg: Message = {
      id: Date.now().toString(),
      role: 'user',
      text: input,
      timestamp: new Date().toLocaleTimeString()
    };

    setMessages(prev => [...prev, userMsg]);
    setInput('');
    setIsLoading(true);

    try {
      const res = await axios.post('http://localhost:3001/api/agent/chat', 
        { message: input },
        { headers: { Authorization: `Bearer ${token}` } }
      );

      const agentMsg: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        text: res.data.clarification_question || res.data.reasoning || "Strategy calculated.",
        strategy: res.data,
        timestamp: new Date().toLocaleTimeString()
      };

      setMessages(prev => [...prev, agentMsg]);
      setActiveStrategy(res.data);
      
    } catch (err) {
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div style={{ display: 'flex', gap: '24px', height: '100%' }}>
      {/* Main Terminal */}
      <div className="glass" style={{ flex: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
        <div style={{ padding: '16px 20px', borderBottom: '1px solid var(--border-glass)', display: 'flex', alignItems: 'center', gap: '10px' }}>
          <div style={{ width: 10, height: 10, borderRadius: '50%', background: 'var(--success)' }} />
          <span style={{ fontSize: '14px', fontWeight: 600, color: 'var(--text-dim)' }}>Agent Connection: [STABLE]</span>
        </div>

        <div style={{ flex: 1, overflowY: 'auto', padding: '24px', display: 'flex', flexDirection: 'column', gap: '20px' }}>
          {messages.map((msg) => (
            <div key={msg.id} style={{ 
              display: 'flex', 
              gap: '12px', 
              flexDirection: msg.role === 'user' ? 'row-reverse' : 'row' 
            }}>
              <div style={{ 
                width: 32, height: 32, borderRadius: '8px', 
                background: msg.role === 'user' ? 'rgba(255,255,255,0.1)' : 'linear-gradient(135deg, var(--accent-primary), var(--accent-secondary))',
                display: 'flex', alignItems: 'center', justifyContent: 'center'
              }}>
                {msg.role === 'user' ? <User size={16} /> : <Bot size={16} color="#000" />}
              </div>
              <div style={{ 
                maxWidth: '70%', 
                padding: '12px 16px', 
                borderRadius: '12px', 
                background: msg.role === 'user' ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.2)',
                border: '1px solid var(--border-glass)',
                fontSize: '14px'
              }}>
                {msg.text}
              </div>
            </div>
          ))}
          {isLoading && (
            <div style={{ display: 'flex', gap: '12px' }}>
              <div className="gradient-text mono" style={{ fontSize: '12px' }}>Agent Thinking...</div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        <div style={{ padding: '20px', borderTop: '1px solid var(--border-glass)' }}>
          <div style={{ position: 'relative' }}>
            <input 
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleSend()}
              placeholder={token ? "Enter trade instruction (e.g., Long ETH 5x)..." : "Please Connect Wallet to Begin"}
              disabled={!token || isLoading}
              style={{ 
                width: '100%', 
                background: 'rgba(255,255,255,0.03)', 
                border: '1px solid var(--border-glass)', 
                borderRadius: '10px', 
                padding: '14px 50px 14px 16px',
                color: '#fff',
                outline: 'none',
                transition: 'border-color 0.2s'
              }}
            />
            <button 
              onClick={handleSend}
              disabled={!token || isLoading}
              style={{ position: 'absolute', right: '12px', top: '50%', transform: 'translateY(-50%)', color: 'var(--accent-primary)' }}
            >
              <Send size={20} />
            </button>
          </div>
        </div>
      </div>

      {/* Thought Panel */}
      <div className="glass" style={{ width: '400px', display: 'flex', flexDirection: 'column', backgroundColor: 'rgba(0,0,0,0.2)' }}>
        <div style={{ padding: '20px', borderBottom: '1px solid var(--border-glass)', display: 'flex', alignItems: 'center', gap: '10px' }}>
          <Sparkles size={18} color="var(--accent-primary)" />
          <h3 style={{ fontSize: '15px', fontWeight: 600 }}>Thought Process</h3>
        </div>
        
        <div style={{ flex: 1, padding: '20px', overflowY: 'auto' }}>
          <AnimatePresence mode="wait">
            {!activeStrategy ? (
              <div style={{ textAlign: 'center', paddingTop: '100px', color: 'var(--text-dim)' }}>
                <Activity size={48} style={{ opacity: 0.1, margin: '0 auto 16px' }} />
                <p style={{ fontSize: '13px' }}>Awaiting trade signal to analyze...</p>
              </div>
            ) : (
              <motion.div
                initial={{ opacity: 0, x: 20 }}
                animate={{ opacity: 1, x: 0 }}
                style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}
              >
                <div style={{ padding: '12px', borderRadius: '8px', background: 'rgba(34, 211, 238, 0.05)', border: '1px solid rgba(34, 211, 238, 0.2)' }}>
                  <div style={{ fontSize: '11px', textTransform: 'uppercase', color: 'var(--accent-primary)', marginBottom: '4px' }}>INTENT DETECTED</div>
                  <div style={{ fontSize: '18px', fontWeight: 700 }}>{activeStrategy.intent}</div>
                </div>

                <div className="mono" style={{ fontSize: '12px', padding: '16px', background: '#000', borderRadius: '8px', color: '#10b981', overflow: 'auto' }}>
                  <pre>{JSON.stringify(activeStrategy, null, 2)}</pre>
                </div>

                {activeStrategy.suggested_size_usd && (
                   <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                     <div className="glass" style={{ padding: '16px' }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
                          <CheckCircle size={16} color="var(--success)" />
                          <span style={{ fontSize: '13px', fontWeight: 600 }}>Risk Engine Suggestion</span>
                        </div>
                        <div style={{ fontSize: '24px', fontWeight: 700 }}>${activeStrategy.suggested_size_usd}</div>
                        <div style={{ fontSize: '12px', color: 'var(--text-dim)' }}>Calculated as 2% of Current Equity</div>
                     </div>
                     
                     <button 
                        className="glass-interactive"
                        onClick={async () => {
                           setIsLoading(true);
                           try {
                              const res = await axios.post('http://localhost:3001/api/agent/execute', 
                                 activeStrategy,
                                 { headers: { Authorization: `Bearer ${token}` } }
                              );
                              setMessages(prev => [...prev, {
                                 id: Date.now().toString(),
                                 role: 'assistant',
                                 text: `✅ Order Executed! Transaction ID: ${res.data.data?.orderId || 'PENDING'}`,
                                 timestamp: new Date().toLocaleTimeString()
                              }]);
                              setActiveStrategy(null);
                           } catch (err: any) {
                              setMessages(prev => [...prev, {
                                 id: Date.now().toString(),
                                 role: 'assistant',
                                 text: `❌ Execution Failed: ${err.response?.data?.details || err.message}`,
                                 timestamp: new Date().toLocaleTimeString()
                              }]);
                           } finally {
                              setIsLoading(false);
                           }
                        }}
                        style={{ 
                           padding: '14px', 
                           borderRadius: '10px', 
                           background: 'linear-gradient(90deg, var(--accent-primary), var(--accent-secondary))',
                           color: '#000',
                           fontWeight: 700,
                           fontSize: '14px',
                           textTransform: 'uppercase',
                           letterSpacing: '1px'
                        }}
                     >
                        Confirm Execution
                     </button>
                   </div>
                )}
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </div>
    </div>
  );
};

export default ChatTerminal;
