import { useState, type FormEvent } from 'react';
import { FaMicrophone, FaCog } from 'react-icons/fa';
import { VOICE_OPTIONS } from '../utils/constants';
import type { TTSRequest } from '../types';

interface TTSFormProps {
  onSubmit: (request: TTSRequest) => void;
  loading: boolean;
}

export const TTSForm = ({ onSubmit, loading }: TTSFormProps) => {
  const [text, setText] = useState('');
  const [voiceId, setVoiceId] = useState('piper_vi_vais1000');
  const [lengthScale, setLengthScale] = useState(1.0);
  const [noiseScale, setNoiseScale] = useState(0.667);
  const [noiseWScale, setNoiseWScale] = useState(0.8);
  const [volume, setVolume] = useState(1.0);

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    onSubmit({
      text,
      voice_id: voiceId,
      length_scale: lengthScale,
      noise_scale: noiseScale,
      noise_w_scale: noiseWScale,
      volume,
    });
  };

  const isPiperVoice = voiceId.startsWith('piper');

  return (
    <form onSubmit={handleSubmit} className="glass p-6 space-y-6">
      {/* Section 1: Text Input */}
      <div className="border-l-4 border-blue-900 pl-4">
        <div className="flex justify-between items-center mb-3">
          <label className="font-bold text-blue-900 uppercase tracking-wide text-sm">
            01. Văn bản đầu vào (Input Text)
          </label>
          <span className="text-sm text-gray-600 font-mono bg-gray-100 px-2 py-1 border border-gray-300">
            {text.length} ký tự
          </span>
        </div>
        <textarea
          value={text}
          onChange={(e) => setText(e.target.value)}
          required
          placeholder="Nhập văn bản tiếng Việt tại đây...

Ví dụ: Xin chào Việt Nam! Chúc bạn một ngày tốt lành."
          className="w-full p-4 border-2 border-gray-300 focus:border-blue-900 focus:outline-none text-base font-mono bg-white resize-none"
          rows={8}
        />
      </div>

      {/* Section 2: Voice Selection */}
      <div className="border-l-4 border-blue-900 pl-4">
        <label className="block font-bold text-blue-900 uppercase tracking-wide text-sm mb-3 flex items-center gap-2">
          <FaMicrophone className="text-blue-900" />
          02. Lựa chọn giọng đọc (Voice Selection)
        </label>
        <select
          value={voiceId}
          onChange={(e) => setVoiceId(e.target.value)}
          className="w-full p-3 border-2 border-gray-300 focus:border-blue-900 focus:outline-none text-base bg-white font-semibold"
        >
          {VOICE_OPTIONS.map((voice) => (
            <option key={voice.id} value={voice.id}>
              {voice.label} - {voice.description}
            </option>
          ))}
        </select>
        <div className="mt-2 bg-blue-50 border border-blue-200 p-3 text-sm text-gray-700">
          <strong>Lưu ý:</strong> Giọng Piper hỗ trợ đầy đủ tham số. MMS VITS và XTTS chỉ hỗ trợ tốc độ và âm lượng.
        </div>
      </div>

      {/* Section 3: Parameters */}
      <div className="border-l-4 border-blue-900 pl-4">
        <label className="block font-bold text-blue-900 uppercase tracking-wide text-sm mb-4 flex items-center gap-2">
          <FaCog className="text-blue-900" />
          03. Tham số tổng hợp (Synthesis Parameters)
        </label>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Speed */}
          <ParameterControl
            label="Tốc độ (Speed)"
            value={lengthScale}
            onChange={setLengthScale}
            min={0.5}
            max={2.0}
            step={0.05}
            unit=""
            description="0.5 = Nhanh | 1.0 = Bình thường | 2.0 = Chậm"
          />

          {/* Volume */}
          <ParameterControl
            label="Âm lượng (Volume)"
            value={volume}
            onChange={setVolume}
            min={0.2}
            max={1.5}
            step={0.05}
            unit=""
            description="0.2 = Nhỏ | 1.0 = Vừa | 1.5 = To"
          />

          {/* Noise (Piper only) */}
          {isPiperVoice && (
            <>
              <ParameterControl
                label="Noise Scale"
                value={noiseScale}
                onChange={setNoiseScale}
                min={0.1}
                max={1.5}
                step={0.01}
                unit=""
                description="Điều chỉnh độ nhiễu giọng nói (Chỉ Piper)"
                precision={3}
              />

              <ParameterControl
                label="Noise W Scale"
                value={noiseWScale}
                onChange={setNoiseWScale}
                min={0.1}
                max={1.5}
                step={0.01}
                unit=""
                description="Điều chỉnh độ rộng nhiễu (Chỉ Piper)"
                precision={2}
              />
            </>
          )}
        </div>
      </div>

      {/* Submit Button */}
      <div className="border-t-2 border-gray-300 pt-6">
        <button
          type="submit"
          disabled={loading || !text}
          className={`w-full btn-primary flex items-center justify-center gap-3 ${
            loading || !text ? 'opacity-50 cursor-not-allowed' : ''
          }`}
        >
          {loading ? (
            <>
              <div className="spinner w-5 h-5" />
              <span>Đang xử lý văn bản...</span>
            </>
          ) : (
            <>
              <span>▶</span>
              <span>Thực hiện tổng hợp giọng nói (Execute Synthesis)</span>
            </>
          )}
        </button>

        {loading && (
          <div className="mt-4 bg-yellow-50 border-2 border-yellow-400 p-4 text-center">
            <p className="text-sm font-semibold text-gray-800">
              ⚡ Hệ thống đang xử lý yêu cầu...
            </p>
            <p className="text-xs text-gray-600 mt-1">
              Thời gian xử lý: 5-15 giây tùy độ dài văn bản
            </p>
            <div className="mt-3 flex justify-center space-x-2">
              {[0, 1, 2].map((i) => (
                <div
                  key={i}
                  className="w-2 h-2 bg-blue-900 rounded-full animate-bounce"
                  style={{ animationDelay: `${i * 0.15}s` }}
                />
              ))}
            </div>
          </div>
        )}
      </div>
    </form>
  );
};

// Parameter Control Component
interface ParameterControlProps {
  label: string;
  value: number;
  onChange: (value: number) => void;
  min: number;
  max: number;
  step: number;
  unit: string;
  description: string;
  precision?: number;
}

const ParameterControl = ({
  label,
  value,
  onChange,
  min,
  max,
  step,
  unit,
  description,
  precision = 2,
}: ParameterControlProps) => {
  return (
    <div className="bg-gray-50 p-4 border border-gray-300">
      <div className="flex justify-between items-center mb-2">
        <label className="font-semibold text-gray-800 text-sm">{label}</label>
        <span className="font-mono text-blue-900 font-bold bg-white px-2 py-1 border border-gray-300">
          {value.toFixed(precision)}{unit}
        </span>
      </div>
      <input
        type="range"
        value={value}
        onChange={(e) => onChange(parseFloat(e.target.value))}
        min={min}
        max={max}
        step={step}
        className="w-full h-2 bg-gray-300 appearance-none cursor-pointer accent-blue-900"
      />
      <p className="text-xs text-gray-600 mt-2">{description}</p>
    </div>
  );
};
