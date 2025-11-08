import axios from 'axios';
import type { TTSRequest, TTSResponse } from '../types';

const API_BASE_URL = 'http://127.0.0.1:8000/api';
const BACKEND_BASE_URL = 'http://127.0.0.1:8000';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const ttsService = {
  synthesize: async (request: TTSRequest): Promise<TTSResponse> => {
    const response = await apiClient.post<TTSResponse>('/inspect', request);
    
    // Convert relative URLs to absolute URLs
    const data = response.data;
    if (data.audio_url && !data.audio_url.startsWith('http')) {
      data.audio_url = `${BACKEND_BASE_URL}${data.audio_url}`;
    }
    if (data.mel_url && !data.mel_url.startsWith('http')) {
      data.mel_url = `${BACKEND_BASE_URL}${data.mel_url}`;
    }
    
    return data;
  },
};

export default ttsService;
