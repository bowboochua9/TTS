export interface TTSRequest {
  text: string;
  voice_id: string;
  length_scale: number;
  noise_scale: number;
  noise_w_scale: number;
  volume: number;
}

export interface TTSResponse {
  audio_url: string;
  mel_url: string | null;
  segments: number;
  normalized_text: string;
  segments_texts: string[];
  phonemes: string;
  duration_seconds: number;
  sample_rate: number;
  voice_id: string;
  voice_label: string;
}

export interface VoiceOption {
  id: string;
  label: string;
  description: string;
  emoji: string;
}
