import type { VoiceOption } from '../types';

export const VOICE_OPTIONS: VoiceOption[] = [
  {
    id: 'piper_vi_vais1000',
    label: 'Piper – VAIS1000',
    description: 'Giọng nữ miền Bắc, tự nhiên',
    emoji: '🎵',
  },
  {
    id: 'piper_vi_25hours',
    label: 'Piper – 25 hours',
    description: 'Giọng đơn, chất lượng cao',
    emoji: '🎵',
  },
  {
    id: 'mms_vi_vits',
    label: 'MMS VITS',
    description: 'Facebook MMS TTS Vietnamese',
    emoji: '🎵',
  },
  {
    id: 'xtts_vi_capleaf',
    label: 'XTTS – Capleaf',
    description: 'viXTTS - Chất lượng cao',
    emoji: '🎵',
  },
];

export const formatDuration = (seconds: number): string => {
  const mins = Math.floor(seconds / 60);
  const secs = Math.floor(seconds % 60);
  return `${mins}:${secs.toString().padStart(2, '0')}`;
};
