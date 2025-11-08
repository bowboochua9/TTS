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
const phonemeNode = document.getElementById("phoneme-output");
const melNode = document.getElementById("mel-image");

const normalizeBtn = document.getElementById("normalize-btn");
const normalizeHint = document.getElementById("normalize-hint");
const normalizedInput = document.getElementById("normalized_text");
const temperatureInput = document.getElementById("temperature");
const topPInput = document.getElementById("top_p");
const topKInput = document.getElementById("top_k");
const repetitionPenaltyInput = document.getElementById("repetition_penalty");
const lengthPenaltyInput = document.getElementById("length_penalty");
const volumeInput = document.getElementById("volume");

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
    const paramsNote = "Điều chỉnh temperature, top-p, top-k để kiểm soát độ đa dạng.";
    voiceInfo.textContent = `${description} ${paramsNote}`.trim();
}

updateVoiceHelper();
voiceSelect.addEventListener("change", updateVoiceHelper);

function parseFloatWithFallback(value, fallback) {
    const parsed = Number.parseFloat(value);
    return Number.isFinite(parsed) ? parsed : fallback;
}

function parseIntWithFallback(value, fallback) {
    const parsed = Number.parseInt(value, 10);
    return Number.isFinite(parsed) ? parsed : fallback;
}

function resetOutputs() {
    pipelinePanel.hidden = true;
    resultPanel.hidden = true;
    normalizedOutput.textContent = "";
    segmentsOutput.innerHTML = "";
    if (phonemeNode) {
        phonemeNode.textContent = "";
    }
    if (melNode) {
        melNode.hidden = true;
        melNode.removeAttribute("src");
    }
    audioPlayer.pause();
    audioPlayer.removeAttribute("src");
    audioPlayer.load();
    downloadLink.href = "#";
    voiceMeta.textContent = "";
    durationMeta.textContent = "";
    segmentsMeta.textContent = "";
    sampleRateMeta.textContent = "";
}

function renderSegments(segments) {
    segmentsOutput.innerHTML = "";
    if (!Array.isArray(segments) || segments.length === 0) {
        return false;
    }
    segments.forEach((segment, index) => {
        const li = document.createElement("li");
        li.textContent = `${index + 1}. ${segment}`;
        segmentsOutput.appendChild(li);
    });
    return true;
}

async function handleNormalize() {
    const rawText = form.text.value.trim();
    if (!rawText) {
        errorBox.textContent = "Vui lòng nhập văn bản trước khi chuẩn hóa.";
        return;
    }

    errorBox.textContent = "";
    statusBox.textContent = "Đang chuẩn hóa văn bản...";
    normalizeHint.textContent = "Đang xử lý...";
    normalizeBtn.disabled = true;
    submitBtn.disabled = true;
    resetOutputs();

    try {
        const response = await fetch("/normalize", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ text: form.text.value }),
        });

        if (!response.ok) {
            const detail = await response.json().catch(() => ({}));
            const message = detail?.detail || "Không thể chuẩn hóa văn bản.";
            throw new Error(message);
        }

        const data = await response.json();
        normalizedInput.disabled = false;
        normalizedInput.value = data.normalized_text || "";
        normalizedInput.focus();
        normalizeHint.textContent = "Đã chuẩn hóa. Bạn có thể chỉnh sửa trước khi tổng hợp.";
        statusBox.textContent = "Đã chuẩn hóa. Kiểm tra nội dung trước khi tổng hợp.";
    } catch (error) {
        console.error(error);
        errorBox.textContent = error.message;
        statusBox.textContent = "";
        normalizeHint.textContent = "Không thể chuẩn hóa văn bản. Thử lại.";
    } finally {
        normalizeBtn.disabled = false;
        submitBtn.disabled = false;
    }
}

normalizeBtn.addEventListener("click", handleNormalize);

normalizedInput.addEventListener("input", () => {
    if (normalizedInput.disabled) {
        return;
    }
    errorBox.textContent = "";
    statusBox.textContent = "Đã chỉnh sửa văn bản chuẩn hóa. Sẵn sàng tổng hợp.";
});

form.text.addEventListener("input", () => {
    statusBox.textContent = "";
});

form.addEventListener("submit", async (event) => {
    event.preventDefault();

    errorBox.textContent = "";
    const rawText = form.text.value.trim();
    if (!rawText) {
        errorBox.textContent = "Vui lòng nhập văn bản trước khi tổng hợp.";
        return;
    }

    const normalizedText = normalizedInput.disabled ? "" : normalizedInput.value.trim();
    if (!normalizedText) {
        errorBox.textContent = "Vui lòng chuẩn hóa và kiểm tra văn bản trước khi tổng hợp.";
        return;
    }

    statusBox.textContent = "Đang tổng hợp giọng nói...";
    submitBtn.disabled = true;
    resetOutputs();

    const payload = {
        text: form.text.value,
        normalized_text: normalizedText,
        voice_id: voiceSelect.value,
        temperature: parseFloatWithFallback(temperatureInput.value, 0.3),
        top_p: parseFloatWithFallback(topPInput.value, 0.85),
        top_k: parseIntWithFallback(topKInput.value, 30),
        repetition_penalty: parseFloatWithFallback(repetitionPenaltyInput.value, 10.0),
        length_penalty: parseFloatWithFallback(lengthPenaltyInput.value, 1.0),
        volume: parseFloatWithFallback(volumeInput.value, 1.0),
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

        normalizedInput.disabled = false;
        normalizedInput.value = data.normalized_text || normalizedText;
        normalizedOutput.textContent = data.normalized_text || "";
        renderSegments(data.segments_texts);
        pipelinePanel.hidden = false;

        const bust = `?t=${Date.now()}`;
        const audioUrl = `${data.audio_url}${bust}`;
        if (phonemeNode) {
            phonemeNode.textContent = data.phonemes || "";
        }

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
