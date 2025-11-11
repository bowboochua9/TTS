import { FaDownload, FaPlay } from 'react-icons/fa';
import type { TTSResponse } from '../types';
import { formatDuration } from '../utils/constants';

interface AudioPlayerProps {
  data: TTSResponse;
}

export const AudioPlayer = ({ data }: AudioPlayerProps) => {
  return (
    <div className="glass p-6 border-l-4 border-blue-900">
      {/* Header */}
      <div className="border-b-2 border-blue-900 pb-4 mb-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="bg-blue-900 text-white w-10 h-10 flex items-center justify-center">
              <FaPlay className="text-sm" />
            </div>
            <div>
              <h3 className="text-lg font-bold text-blue-900 uppercase tracking-wide">
                Audio Output
              </h3>
              <p className="text-sm text-gray-600 font-mono">
                {formatDuration(data.duration_seconds)} | {data.sample_rate} Hz
              </p>
            </div>
          </div>
          <a
            href={data.audio_url}
            download
            className="flex items-center gap-2 bg-blue-900 hover:bg-blue-800 text-white px-4 py-2 font-semibold text-sm uppercase tracking-wide border-2 border-blue-900 transition-colors"
          >
            <FaDownload />
            Tải file WAV
          </a>
        </div>
      </div>
      
      {/* Audio Player */}
      <div className="bg-gray-50 p-4 border border-gray-300">
        <audio
          controls
          src={data.audio_url}
          className="w-full"
          crossOrigin="anonymous"
          preload="metadata"
          onError={(e) => {
            console.error('Audio playback error:', e);
            console.log('Audio URL:', data.audio_url);
          }}
          style={{
            outline: 'none',
          }}
        />
        <div className="mt-2 text-xs text-gray-500">
          <strong>File:</strong> <span className="font-mono break-all">{data.audio_url}</span>
        </div>
      </div>
      
      {/* Metadata */}
      <div className="mt-4 grid grid-cols-3 gap-4 text-center text-sm">
        <div className="bg-gray-50 p-3 border border-gray-300">
          <div className="font-bold text-blue-900">{data.segments}</div>
          <div className="text-gray-600 text-xs uppercase">Segments</div>
        </div>
        <div className="bg-gray-50 p-3 border border-gray-300">
          <div className="font-bold text-blue-900">{formatDuration(data.duration_seconds)}</div>
          <div className="text-gray-600 text-xs uppercase">Duration</div>
        </div>
        <div className="bg-gray-50 p-3 border border-gray-300">
          <div className="font-bold text-blue-900">{data.sample_rate}</div>
          <div className="text-gray-600 text-xs uppercase">Sample Rate</div>
        </div>
      </div>
    </div>
  );
};
