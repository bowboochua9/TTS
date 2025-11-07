const form = document.getElementById("tts-form");
const submitBtn = document.getElementById("submit-btn");
const errorBox = document.getElementById("error");
const statusBox = document.getElementById("status");
const resultPanel = document.getElementById("result");
const pipelinePanel = document.getElementById("pipeline");
const voiceSelect = document.getElementById("voice_id");
const voiceInfo = document.getElementById("voice-info");
const audioPlayer = document.getElementById("audio-player");
const voiceMeta = document.getElementById("meta-voice");
const durationMeta = document.getElementById("meta-duration");
const segmentsMeta = document.getElementById("meta-segments");
const sampleRateMeta = document.getElementById("meta-samplerate");
const downloadLink = document.getElementById("download-link");
const normalizedOutput = document.getElementById("normalized-output");
const segmentsOutput = document.getElementById("segments-output");

function formatDuration(seconds) {
    if (!Number.isFinite(seconds)) {
        return "--";
    }
    const clamped = Math.max(0, seconds);
    const minutes = Math.floor(clamped / 60);
    const secs = Math.floor(clamped % 60).toString().padStart(2, "0");
    return `${minutes}:${secs}`;
}

function updateVoiceHelper() {
    const selected = voiceSelect.selectedOptions[0];
    if (!selected) {
        voiceInfo.textContent = "";
        return;
    }
    const description = selected.dataset.description || "";
    const provider = selected.dataset.provider || "";
    const paramsNote = provider === "piper"
        ? "Có thể tinh chỉnh length / noise."
        : "Các tham số length / noise hiện bị bỏ qua cho mô hình này.";
    voiceInfo.textContent = `${description} ${paramsNote}`.trim();
}

updateVoiceHelper();
voiceSelect.addEventListener("change", updateVoiceHelper);

form.addEventListener("submit", async (event) => {
    event.preventDefault();

    errorBox.textContent = "";
    statusBox.textContent = "Đang tổng hợp giọng nói...";
    submitBtn.disabled = true;
    resultPanel.hidden = true;
    pipelinePanel.hidden = true;

    const payload = {
        text: form.text.value,
        voice_id: voiceSelect.value,
        length_scale: Number.parseFloat(form.length.value),
        noise_scale: Number.parseFloat(form.noise.value),
        noise_w_scale: Number.parseFloat(form.noise_w.value),
        volume: Number.parseFloat(form.volume.value),
    };

    try {
        const response = await fetch("/inspect_stages", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
        });

        if (!response.ok) {
            const detail = await response.json().catch(() => ({}));
            const message = detail?.detail || "Không thể tổng hợp giọng nói.";
            throw new Error(message);
        }

        const data = await response.json();

    normalizedOutput.textContent = data.normalized_text || "";
        segmentsOutput.innerHTML = "";
        if (Array.isArray(data.segments_texts) && data.segments_texts.length > 0) {
            for (const [index, segment] of data.segments_texts.entries()) {
                const li = document.createElement("li");
                li.textContent = `${index + 1}. ${segment}`;
                segmentsOutput.appendChild(li);
            }
            pipelinePanel.hidden = false;
        }

        const bust = `?t=${Date.now()}`;
        const audioUrl = `${data.audio_url}${bust}`;
        // show phoneme approximation
        const phonemeNode = document.getElementById("phoneme-output");
        if (phonemeNode) {
            phonemeNode.textContent = data.phonemes || "";
        }

        // show mel spectrogram image if available
        const melNode = document.getElementById("mel-image");
        if (melNode) {
            if (data.mel_url) {
                melNode.src = `${data.mel_url}${bust}`;
                melNode.hidden = false;
            } else {
                melNode.hidden = true;
            }
        }
        audioPlayer.src = audioUrl;
        downloadLink.href = audioUrl;
        durationMeta.textContent = `Thời lượng: ${formatDuration(data.duration_seconds)} (mm:ss)`;
        segmentsMeta.textContent = `Số đoạn: ${data.segments}`;
        voiceMeta.textContent = `Giọng: ${data.voice_label}`;
        sampleRateMeta.textContent = `Tần số mẫu: ${Math.round(data.sample_rate)} Hz`;

        audioPlayer.load();
        audioPlayer.oncanplay = () => {
            audioPlayer.oncanplay = null;
            audioPlayer.play().catch(() => {});
        };

        resultPanel.hidden = false;
        statusBox.textContent = "Hoàn tất.";
    } catch (error) {
        console.error(error);
        errorBox.textContent = error.message;
        statusBox.textContent = "";
    } finally {
        submitBtn.disabled = false;
    }
});
