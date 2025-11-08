import { AnimatedBackground } from './components/AnimatedBackground';
import { TTSForm } from './components/TTSForm';
import { AudioPlayer } from './components/AudioPlayer';
import { ResultDisplay } from './components/ResultDisplay';
import { useTTS } from './hooks/useTTS';

function App() {
  const { data, loading, error, synthesize } = useTTS();

  return (
    <div className="min-h-screen relative bg-gray-100">
      <AnimatedBackground />
      
      {/* Top Military Header Bar */}
      <div className="bg-blue-900 text-white py-3 border-b-4 border-yellow-500">
        <div className="container mx-auto px-4 max-w-7xl">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <div>
                <h1 className="text-xl font-bold uppercase tracking-wider">
                  Hệ thống Text-to-Speech
                </h1>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div className="container mx-auto px-4 py-8 max-w-7xl relative z-10">
        {/* System Title */}
        <div className="bg-white border-2 border-blue-900 p-6 mb-6 shadow-md">
          <div className="text-center">
            <h2 className="text-3xl font-bold text-blue-900 uppercase tracking-wide mb-2">
              🇻🇳 Hệ Thống Chuyển Đổi Văn Bản Thành Giọng Nói
            </h2>
            <p className="text-gray-700 font-semibold">
              VIETNAMESE TEXT-TO-SPEECH SYSTEM
            </p>
            <div className="mt-3 flex items-center justify-center gap-4 text-sm text-gray-600">
              <span className="px-3 py-1 bg-blue-100 border border-blue-300">
                Classification: INTERNAL USE
              </span>
              <span className="px-3 py-1 bg-green-100 border border-green-300">
                Status: OPERATIONAL
              </span>
            </div>
          </div>
        </div>

        {/* Main Form */}
        <TTSForm onSubmit={synthesize} loading={loading} />

        {/* Error Display */}
        {error && (
          <div className="mt-6 glass p-6 border-l-4 border-red-600">
            <div className="flex items-start gap-3">
              <div className="bg-red-600 text-white w-10 h-10 flex items-center justify-center font-bold">
                !
              </div>
              <div>
                <h3 className="text-lg font-bold text-red-900 uppercase">Lỗi Hệ Thống</h3>
                <p className="text-red-700 mt-1">{error}</p>
                <p className="text-sm text-gray-600 mt-2">
                  Vui lòng kiểm tra kết nối hoặc liên hệ quản trị viên hệ thống.
                </p>
              </div>
            </div>
          </div>
        )}

        {/* Results */}
        {data && (
          <div className="mt-8 space-y-6">
            <AudioPlayer data={data} />
            <ResultDisplay data={data} />
          </div>
        )}

        {/* Footer */}
        <footer className="mt-12 bg-white border-2 border-blue-900 p-6 shadow-md">
          <div className="text-center space-y-3">
            <div className="flex items-center justify-center gap-6 text-sm font-semibold text-gray-700">
              <span className="px-3 py-1 bg-blue-50 border border-blue-200">FastAPI Backend</span>
              <span className="px-3 py-1 bg-blue-50 border border-blue-200">Piper TTS</span>
              <span className="px-3 py-1 bg-blue-50 border border-blue-200">MMS VITS</span>
              <span className="px-3 py-1 bg-blue-50 border border-blue-200">XTTS Engine</span>
            </div>
            <div className="border-t pt-3 text-xs text-gray-600">
              <p className="font-semibold">
                © 2025
              </p>
              <p className="mt-1">
                Developed with React + TypeScript + Vite | For Internal Military Use Only
              </p>
            </div>
          </div>
        </footer>
      </div>
    </div>
  );
}

export default App;
