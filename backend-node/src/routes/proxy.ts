import { Router, Request, Response } from 'express';
import axios from 'axios';
import { generateToken, authenticateToken, AuthRequest } from '../middleware/auth';

const router = Router();
const FASTAPI_URL = process.env.FASTAPI_URL || 'http://localhost:8000';

/**
 * 🔓 AUTHENTICATION - LOGIN
 * For the demo, exchange a wallet address for a 24h JWT.
 */
router.post('/auth/login', (req: Request, res: Response) => {
  const { walletAddress } = req.body;
  
  if (!walletAddress) {
    return res.status(400).json({ error: 'Wallet address required' });
  }

  const token = generateToken(walletAddress);
  console.log(`[Auth] Issued JWT for ${walletAddress}`);
  
  res.json({
    success: true,
    token,
    walletAddress
  });
});

/**
 * 🤖 AGENT - CHAT PROXY
 * Routes natural language to Python Intelligence Layer.
 */
router.post('/agent/chat', authenticateToken, async (req: AuthRequest, res: Response) => {
  try {
    const response = await axios.post(`${FASTAPI_URL}/intelligence/chat`, req.body);
    res.json(response.data);
  } catch (error: any) {
    console.error('[Proxy Error] Chat failed:', error.message);
    res.status(error.response?.status || 500).json({
      error: 'FastAPI Proxy Error',
      details: error.response?.data?.detail || error.message
    });
  }
});

/**
 * ⚡ AGENT - EXECUTION PROXY
 * Routes a confirmed strategy to the Execution Layer.
 */
router.post('/agent/execute', authenticateToken, async (req: AuthRequest, res: Response) => {
  try {
    const response = await axios.post(`${FASTAPI_URL}/execution/execute`, req.body);
    res.json(response.data);
  } catch (error: any) {
    res.status(error.response?.status || 500).json({
      error: 'Execution Proxy Error',
      details: error.response?.data?.detail
    });
  }
});

/**
 * 📊 AGENT - STATUS PROXY
 * Fetches live account status (balance, positions).
 */
router.get('/agent/status', authenticateToken, async (req: AuthRequest, res: Response) => {
  try {
    const response = await axios.get(`${FASTAPI_URL}/account/status`);
    res.json(response.data);
  } catch (error: any) {
    res.status(500).json({ error: 'Status Proxy Error' });
  }
});

/**
 * 🛡️ AGENT - AUDIT PROXY
 * Fetches OWS policy rejection logs.
 */
router.get('/agent/audit', authenticateToken, async (req: AuthRequest, res: Response) => {
  try {
    const response = await axios.get(`${FASTAPI_URL}/security/audit`);
    res.json(response.data);
  } catch (error: any) {
    res.status(500).json({ error: 'Audit Proxy Error' });
  }
});

export default router;
