import { useState } from 'react';
import { ttsService } from '../services/tts.service';
import type { TTSRequest, TTSResponse } from '../types';

interface UseTTSReturn {
  data: TTSResponse | null;
  loading: boolean;
  error: string | null;
  synthesize: (request: TTSRequest) => Promise<void>;
  reset: () => void;
}

export const useTTS = (): UseTTSReturn => {
  const [data, setData] = useState<TTSResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const synthesize = async (request: TTSRequest) => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await ttsService.synthesize(request);
      setData(response);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Có lỗi xảy ra khi xử lý');
      setData(null);
    } finally {
      setLoading(false);
    }
  };

  const reset = () => {
    setData(null);
    setError(null);
  };

  return { data, loading, error, synthesize, reset };
};
