

import os

import re
import numpy as np
import torch

from huggingface_hub import snapshot_download
from TTS.tts.configs.xtts_config import XttsConfig
from TTS.tts.models.xtts import Xtts

from tqdm import tqdm

snapshot_download(repo_id="capleaf/viXTTS",
                  repo_type="model",
                  local_dir="model")

config = XttsConfig()
config.load_json("./model/config.json")
XTTS_MODEL = Xtts.init_from_config(config)
XTTS_MODEL.load_checkpoint(config, checkpoint_dir="./model/")
XTTS_MODEL.eval()
if torch.cuda.is_available():
    XTTS_MODEL.cuda()

gpt_cond_latent, speaker_embedding = XTTS_MODEL.get_conditioning_latents(
    audio_path="./model/samples/final_giong.wav",
    gpt_cond_len=XTTS_MODEL.config.gpt_cond_len,
    max_ref_length=XTTS_MODEL.config.max_ref_len,
    sound_norm_refs=XTTS_MODEL.config.sound_norm_refs,
)


def split_text_by_words(text: str, words_per_chunk: int = 100) -> list:
    """Split `text` into chunks with at most `words_per_chunk` words.

    Returns a list of strings where each string is a chunk.
    """
    words = re.findall(r"\S+", text)
    if not words:
        return []
    chunks = []
    for i in range(0, len(words), words_per_chunk):
        chunk_words = words[i : i + words_per_chunk]
        chunks.append(" ".join(chunk_words))
    return chunks


# Replace the single long-text inference with chunked inference (300 words per chunk)
from scipy.io.wavfile import write

original_text = (
    "Trong lịch sử phát triển của nhân loại, có những quốc gia không bước theo con đường tuyến tính của tiến bộ mà lựa chọn một hướng đi táo bạo hơn - đó là quay ngược thời gian để tái hiện lại những giá trị truyền thống đã bị lãng quên. "
)

chunks = split_text_by_words(original_text, words_per_chunk=100)
print(f"Split original text into {len(chunks)} chunk(s) (<=100 words each)")

all_wavs = []
for idx, chunk in tqdm(enumerate(chunks, start=1)):
    print(f"Synthesizing chunk {idx}/{len(chunks)} (words={len(chunk.split())})...")
    out = XTTS_MODEL.inference(
        text=chunk,
        language="vi",
        gpt_cond_latent=gpt_cond_latent,
        speaker_embedding=speaker_embedding,
        temperature=0.3,
        length_penalty=1.0,
        repetition_penalty=10.0,
        top_k=30,
        top_p=0.85,
    )
    # out["wav"] expected to be a 1-D numpy array or similar
    wav = out.get("wav") if isinstance(out, dict) else out
    if wav is None:
        raise RuntimeError("XTTS inference did not return 'wav' data for a chunk")
    all_wavs.append(np.asarray(wav))

if all_wavs:
    combined = np.concatenate(all_wavs, axis=0)
    write("output2.wav", 24000, combined)
    print("Output saved to output2.wav (concatenated chunks)")
else:
    print("No audio produced - no chunks to synthesize.")