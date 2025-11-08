import { FaCheck, FaList, FaFont, FaChartBar } from 'react-icons/fa';
import type { TTSResponse } from '../types';
import { formatDuration } from '../utils/constants';

interface ResultDisplayProps {
  data: TTSResponse;
}

export const ResultDisplay = ({ data }: ResultDisplayProps) => {
  return (
    <div className="space-y-6">
      {/* Section Header */}
      <div className="glass p-4 bg-blue-900 text-white border-b-4 border-yellow-500">
        <h2 className="text-xl font-bold uppercase tracking-wide flex items-center gap-2">
          <FaCheck />
          Kết quả phân tích Pipeline (Pipeline Analysis Results)
        </h2>
      </div>

      {/* Step 1: Normalized Text */}
      <PipelineSection
        step={1}
        title="Văn bản đã chuẩn hóa (Normalized Text)"
        icon={<FaFont />}
      >
        <div className="bg-white p-4 border-2 border-gray-300 font-mono text-sm leading-relaxed">
          {data.normalized_text}
        </div>
        <div className="mt-2 text-xs text-gray-600 bg-gray-50 p-2 border border-gray-300">
          <strong>Mục đích:</strong> Chuyển đổi văn bản thô thành dạng chuẩn, xử lý số, ký tự đặc biệt, và chuẩn hóa chữ viết.
        </div>
      </PipelineSection>

      {/* Step 2: Segments */}
      <PipelineSection
        step={2}
        title="Các đoạn văn bản (Text Segments)"
        icon={<FaList />}
      >
        <div className="bg-white border-2 border-gray-300">
          <div className="bg-gray-100 px-4 py-2 border-b-2 border-gray-300 font-semibold text-sm">
            Tổng số: {data.segments} đoạn
          </div>
          <div className="p-4 max-h-96 overflow-y-auto">
            <ol className="space-y-3">
              {data.segments_texts.map((seg, idx) => (
                <li
                  key={idx}
                  className="flex gap-3 p-3 bg-gray-50 border border-gray-300"
                >
                  <span className="font-bold text-blue-900 bg-blue-100 px-3 py-1 border border-blue-300 flex-shrink-0">
                    {idx + 1}
                  </span>
                  <span className="text-gray-800 font-mono text-sm">{seg}</span>
                </li>
              ))}
            </ol>
          </div>
        </div>
        <div className="mt-2 text-xs text-gray-600 bg-gray-50 p-2 border border-gray-300">
          <strong>Mục đích:</strong> Tách văn bản thành các đoạn nhỏ dựa trên dấu câu để xử lý hiệu quả hơn.
        </div>
      </PipelineSection>

      {/* Step 3: Phonemes (G2P) */}
      <PipelineSection
        step={3}
        title="Chuyển đổi Grapheme → Phoneme (G2P Conversion)"
        icon={<FaFont />}
      >
        <div className="bg-white p-4 border-2 border-gray-300">
          <div className="font-mono text-xs text-gray-800 leading-relaxed break-words whitespace-pre-wrap">
            {data.phonemes}
          </div>
        </div>
        <div className="mt-2 text-xs text-gray-600 bg-gray-50 p-2 border border-gray-300">
          <strong>Mục đích:</strong> Chuyển đổi chữ viết (grapheme) thành âm vị (phoneme) - đại diện âm thanh thực tế của từ.
          <br />
          <strong>Lưu ý:</strong> Đây là phép xấp xỉ sử dụng quy tắc đơn giản. Mô hình TTS thực tế có bộ G2P phức tạp hơn.
        </div>
      </PipelineSection>

      {/* Step 4: Mel Spectrogram */}
      {data.mel_url && (
        <PipelineSection
          step={4}
          title="Mel-Spectrogram Visualization"
          icon={<FaChartBar />}
        >
          <div className="bg-white p-4 border-2 border-gray-300">
            <img
              src={data.mel_url}
              alt="Mel Spectrogram"
              className="w-full border-2 border-gray-400"
              crossOrigin="anonymous"
              onError={(e) => {
                console.error('Failed to load mel spectrogram:', e);
                console.log('Mel URL:', data.mel_url);
                e.currentTarget.style.display = 'none';
                const errorDiv = document.createElement('div');
                errorDiv.className = 'bg-red-50 border border-red-300 p-4 text-red-800 text-sm';
                errorDiv.innerHTML = `<strong>⚠️ Lỗi:</strong> Không thể tải mel-spectrogram. URL: ${data.mel_url}`;
                e.currentTarget.parentElement?.appendChild(errorDiv);
              }}
            />
            <div className="mt-2 text-xs text-gray-500 font-mono break-all">
              <strong>File:</strong> {data.mel_url}
            </div>
          </div>
          <div className="mt-2 text-xs text-gray-600 bg-gray-50 p-2 border border-gray-300">
            <strong>Mục đích:</strong> Biểu đồ mel-spectrogram thể hiện đặc trưng tần số của âm thanh theo thời gian.
            <br />
            <strong>Giải thích:</strong> Trục ngang là thời gian, trục dọc là tần số, màu sắc thể hiện cường độ âm thanh.
          </div>
        </PipelineSection>
      )}

      {/* Summary Statistics */}
      <div className="glass p-6 border-l-4 border-green-600">
        <h3 className="font-bold text-green-900 uppercase tracking-wide text-sm mb-4 flex items-center gap-2">
          <FaCheck className="text-green-600" />
          Tóm tắt kết quả (Summary)
        </h3>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <StatBox
            label="Giọng đọc"
            value={data.voice_label.split('–')[0].trim()}
            sublabel="Voice Model"
          />
          <StatBox
            label="Thời lượng"
            value={formatDuration(data.duration_seconds)}
            sublabel="Duration (mm:ss)"
          />
          <StatBox
            label="Số đoạn"
            value={data.segments.toString()}
            sublabel="Segments"
          />
          <StatBox
            label="Tần số mẫu"
            value={`${data.sample_rate} Hz`}
            sublabel="Sample Rate"
          />
        </div>
      </div>

      {/* Technical Details */}
      <details className="glass p-4 cursor-pointer">
        <summary className="font-bold text-gray-800 uppercase tracking-wide text-sm flex items-center gap-2 select-none hover:text-blue-900">
          <span>▶</span>
          Thông tin kỹ thuật chi tiết (Technical Details)
        </summary>
        <div className="mt-4 bg-gray-50 p-4 border-2 border-gray-300 font-mono text-xs space-y-2">
          <div className="grid grid-cols-2 gap-4">
            <div>
              <strong>Voice ID:</strong> {data.voice_id}
            </div>
            <div>
              <strong>Voice Label:</strong> {data.voice_label}
            </div>
            <div>
              <strong>Sample Rate:</strong> {data.sample_rate} Hz
            </div>
            <div>
              <strong>Duration:</strong> {data.duration_seconds.toFixed(3)} seconds
            </div>
            <div>
              <strong>Segments:</strong> {data.segments}
            </div>
            <div>
              <strong>Audio Format:</strong> WAV (PCM)
            </div>
          </div>
          <div className="border-t pt-2 mt-2">
            <strong>Audio URL:</strong>
            <div className="bg-white p-2 mt-1 border border-gray-300 break-all">
              {data.audio_url}
            </div>
          </div>
          {data.mel_url && (
            <div className="border-t pt-2 mt-2">
              <strong>Mel Spectrogram URL:</strong>
              <div className="bg-white p-2 mt-1 border border-gray-300 break-all">
                {data.mel_url}
              </div>
            </div>
          )}
        </div>
      </details>
    </div>
  );
};

// Pipeline Section Component
interface PipelineSectionProps {
  step: number;
  title: string;
  icon: React.ReactNode;
  children: React.ReactNode;
}

const PipelineSection = ({ step, title, icon, children }: PipelineSectionProps) => {
  return (
    <div className="glass p-6 border-l-4 border-blue-900">
      <div className="flex items-center gap-3 mb-4">
        <div className="bg-blue-900 text-white w-10 h-10 flex items-center justify-center font-bold text-lg">
          {step}
        </div>
        <div className="flex items-center gap-2 text-blue-900">
          {icon}
          <h3 className="font-bold uppercase tracking-wide text-sm">{title}</h3>
        </div>
      </div>
      {children}
    </div>
  );
};

// Stat Box Component
interface StatBoxProps {
  label: string;
  value: string;
  sublabel: string;
}

const StatBox = ({ label, value, sublabel }: StatBoxProps) => {
  return (
    <div className="bg-white p-4 border-2 border-gray-300 text-center">
      <div className="text-2xl font-bold text-blue-900">{value}</div>
      <div className="text-sm font-semibold text-gray-700 mt-1">{label}</div>
      <div className="text-xs text-gray-500 uppercase tracking-wide mt-1">{sublabel}</div>
    </div>
  );
};
