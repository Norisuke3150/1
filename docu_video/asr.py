"""任意: sherpa-onnx + SenseVoice による文字単位タイムスタンプ取得.

モデルが無い・ライブラリが無い場合は None を返し、sync は無音検出ベースにフォールバックする。
セットアップ: tools/setup_asr.sh
"""
import os
from pathlib import Path

MODEL_DIR = Path(os.environ.get(
    "DOCU_ASR_MODEL",
    Path(__file__).resolve().parent.parent / "models" / "sherpa-onnx-sense-voice-zh-en-ja-ko-yue-2024-07-17"))


def available():
    try:
        import sherpa_onnx  # noqa: F401
    except ImportError:
        return False
    return (MODEL_DIR / "tokens.txt").exists() and any(MODEL_DIR.glob("model*.onnx"))


def transcribe_chars(x, sr, segments, max_chunk=20.0):
    """発声区間を ≤max_chunk 秒のチャンクにまとめて認識し [(char, time_sec), ...] を返す."""
    if not available():
        return None
    import sherpa_onnx
    model = MODEL_DIR / "model.int8.onnx"
    if not model.exists():
        model = next(MODEL_DIR.glob("model*.onnx"))
    rec = sherpa_onnx.OfflineRecognizer.from_sense_voice(
        model=str(model), tokens=str(MODEL_DIR / "tokens.txt"),
        language="ja", use_itn=True, num_threads=max(1, os.cpu_count() or 1))
    chunks, cur = [], None
    for a, b in segments:
        if cur and b - cur[0] <= max_chunk:
            cur[1] = b
        else:
            if cur:
                chunks.append(cur)
            cur = [a, b]
    if cur:
        chunks.append(cur)
    chars = []
    for a, b in chunks:
        a0, b0 = max(0.0, a - 0.15), b + 0.15
        s = rec.create_stream()
        s.accept_waveform(sr, x[int(a0 * sr):int(b0 * sr)])
        rec.decode_stream(s)
        r = s.result
        for tok, ts in zip(r.tokens, r.timestamps):
            tok = tok.replace("▁", "")
            for k, ch in enumerate(tok):
                chars.append((ch, a0 + ts + 0.02 * k))
    return chars
