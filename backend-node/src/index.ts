import express, { Request, Response } from 'express';
import cors from 'cors';
import dotenv from 'dotenv';
import proxyRoutes from './routes/proxy';

dotenv.config();

const app = express();
const PORT = process.env.PORT || 3001;

app.use(cors());
app.use(express.json());

// Routes
app.use('/api', proxyRoutes);

// Health Check
app.get('/health', (req: Request, res: Response) => {
  res.status(200).json({ status: 'OK', service: 'backend-node' });
});

app.listen(PORT, () => {
  console.log(`🚀 Node.js Proxy with OWS Safety running on port ${PORT}`);
  console.log(`🔗 Connected to FastAPI at: ${process.env.FASTAPI_URL || 'http://localhost:8000'}`);
});
