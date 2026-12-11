"""切替トリガー（冒頭フレーズ）の発声開始を実測し、カットの開始/終了時刻を決める.

優先順位:
  1. ASR（SenseVoice）で認識した文字列中にトリガーフレーズを曖昧一致 → その先頭文字の時刻
  2. audio_mapping.txt のタイムコードを最寄りの発声開始点（無音明け）にスナップ
  3. estimated_duration_sec の比率配分を最寄りの発声開始点にスナップ
いずれも最後に「無音検出による発声開始点」へ寄せ、開始の lead_sec（0.2 秒）前で切り替える。
"""
import difflib
import re
import unicodedata

from . import asr
from .audio import SR, load_mono, pauses, probe_duration, speech_segments

_PUNCT = re.compile(r"[\s、。，．,.!?！？「」『』（）()…・ー―\-：:；;\"'“”]")


def norm(s):
    return _PUNCT.sub("", unicodedata.normalize("NFKC", s))


def _nearest_onset(t, onsets, window):
    best = None
    for o in onsets:
        if abs(o - t) <= window and (best is None or abs(o - t) < abs(best - t)):
            best = o
    return best


def _find_phrase(chars, phrase, expect, prev_t):
    """chars=[(ch,t)] から phrase に最も近い位置の開始時刻. (time, score)"""
    p = norm(phrase)[:12]
    if not p or not chars:
        return None, 0.0
    seq = [(norm(c), t) for c, t in chars]
    seq = [(c, t) for c, t in seq if c]
    text = "".join(c for c, _ in seq)
    best = (None, 0.0)
    L = len(p)
    for i in range(0, max(1, len(text) - L + 1)):
        t = seq[i][1]
        if t <= prev_t:
            continue
        sm = difflib.SequenceMatcher(None, p, text[i:i + L + 2])
        sc = sm.ratio()
        blk = sm.get_matching_blocks()[0]
        if blk.size == 0 or blk.b > 1:
            continue
        t = seq[i + blk.b][1]                          # 実際に一致した最初の文字の時刻
        if t <= prev_t:
            continue
        if expect is not None:
            sc -= min(0.25, abs(t - expect) / 120)   # 想定時刻から遠いほど減点
        if sc > best[1] + 1e-6:
            best = (t, sc)
    return best


def resolve_audio(episode, beat):
    """Beat 用の音声 (path, offset_sec, max_dur or None) を返す。無ければ (None, 0, None)."""
    from pathlib import Path
    root = Path(episode["_root"])
    a = episode["audio"]
    per_beat = root / a["per_beat"].format(beat=beat)
    if per_beat.exists():
        return per_beat, 0.0, None, "per_beat"
    full = root / a["full"]
    if full.exists():
        return full, None, None, "full"
    return None, 0.0, None, "missing"


def solve(cuts, info, episode, beat, cfg, log=print):
    """cuts の start/end を埋め、(audio_path, audio_offset, total_dur, report) を返す."""
    path, offset, _, mode = resolve_audio(episode, beat)
    report = {"audio_mode": mode, "audio_path": str(path) if path else None, "cuts": []}
    est_total = sum(c.est_dur for c in cuts) or 6.0 * len(cuts)

    if path is None:
        # ドライラン: 音声なし → 推定尺で並べる
        t = 0.0
        for c in cuts:
            d = c.est_dur or est_total / len(cuts)
            c.start, c.end, c.sync_method = t, t + d, "estimated (no audio)"
            t += d
        report["total"] = t
        report["cuts"] = [_row(c) for c in cuts]
        return None, 0.0, t, report, 0.0

    full_dur = probe_duration(path)
    if mode == "full":
        offset = 0.0
        if beat != "B1":
            raise NotImplementedError("full 音声から B2 以降を切り出すには前 Beat の終端が必要: "
                                      "--beat-start を指定するか per-beat WAV を用意してください")
    x = load_mono(path, offset, None if mode == "per_beat" else min(full_dur, est_total * 1.6 + 30))
    segs, thr = speech_segments(x)
    onsets = [a for a, _ in segs]
    report["speech_threshold_db"] = round(thr, 1)
    report["speech_segments"] = len(segs)

    chars = None
    try:
        chars = asr.transcribe_chars(x, SR, segs)
    except Exception as e:  # ASR 失敗時は無音検出にフォールバック
        log(f"[sync] ASR 失敗のため無音検出にフォールバック: {e}")
    report["asr"] = bool(chars)
    if chars:
        report["asr_text"] = "".join(c for c, _ in chars)

    audio_len = len(x) / SR
    # Beat 終端
    if mode == "per_beat":
        beat_end = audio_len
    else:
        beat_end = None
        nb = info.get("next_beat_first")
        if nb:
            cid, m = nb
            t_next, sc = None, 0.0
            if chars:
                for ph in (m["trigger"], m.get("kana", "")):
                    if ph:
                        tt, ss = _find_phrase(chars, ph, m["tc"], est_total * 0.6)
                        if tt is not None and ss > sc:
                            t_next, sc = tt, ss
            report["next_beat_match"] = {"cut": cid, "t": t_next, "score": round(sc, 2)}
            if sc < 0.5:
                t_next = None
            if t_next is None and m["tc"] is not None:
                t_next = _nearest_onset(m["tc"], onsets, 1.5) or m["tc"]
            if t_next:
                nb_on = _nearest_onset(t_next, [o for o in onsets if o <= t_next + 0.05], 0.35) or t_next
                last_end = max([b for a, b in segs if b <= nb_on - 0.05] or [nb_on - cfg.lead_sec])
                if chars:   # 文字を含む最後の発声区間の終わり（息継ぎ等の短いノイズを除外）
                    lc = [t for ch, t in chars if t < nb_on - 0.05 and norm(ch)]
                    if lc:
                        seg = [b for a, b in segs if a - 0.1 <= lc[-1] <= b + 0.1]
                        if seg:
                            last_end = seg[-1]
                beat_end = min(nb_on - 0.1, last_end + 0.8)
                report["next_beat_onset"] = round(nb_on, 3)
        if beat_end is None:
            ps = pauses(segs, 0.4)
            beat_end = min(ps, key=lambda p: abs(p[0] - est_total))[0] + 0.3 if ps else est_total
    scale = beat_end / est_total if est_total else 1.0

    prev = -1.0
    cum = 0.0
    for i, c in enumerate(cuts):
        expect = c.tc_hint if c.tc_hint is not None else cum * scale
        onset, method = None, ""
        if i == 0:
            onset = onsets[0] if onsets else 0.0
            method = "first-cut (t=0)"
        else:
            if chars and (c.trigger or c.trigger_kana):
                t, sc = None, 0.0
                for ph in (c.trigger, c.trigger_kana):
                    if ph:
                        tt, ss = _find_phrase(chars, ph, expect, prev + 0.3)
                        if tt is not None and ss > sc:
                            t, sc = tt, ss
                if t is not None and sc >= 0.5:
                    snap = _nearest_onset(t, [o for o in onsets if o <= t + 0.05], 0.35)
                    onset, method = (snap if snap is not None else t), f"asr-match({sc:.2f})"
            if onset is None and c.tc_hint is not None:
                snap = _nearest_onset(c.tc_hint, [o for o in onsets if o > prev + 0.3], 1.2)
                onset = snap if snap is not None else c.tc_hint
                method = "mapping-tc→onset" if snap is not None else "mapping-tc (no onset nearby)"
            if onset is None:
                cand = [o for o in onsets if o > prev + 0.3]
                snap = _nearest_onset(expect, cand, 3.0)
                onset = snap if snap is not None else expect
                method = "estimate→onset" if snap is not None else "estimate only"
        c.speech_onset = onset
        c.sync_method = method
        c.start = 0.0 if i == 0 else max(prev + 0.5, onset - cfg.lead_sec)
        prev = c.start
        cum += c.est_dur or est_total / len(cuts)
    lead = float(episode.get("lead_in_silence", {}).get(beat, 0.0))
    if lead:
        for c in cuts:
            if c.speech_onset is not None:
                c.speech_onset += lead
            if c is not cuts[0]:
                c.start += lead
        beat_end += lead
    report["lead_in_silence"] = lead
    report["speech_onsets"] = [round(o + lead, 3) for o in onsets if o + lead <= beat_end]
    for a, b in zip(cuts, cuts[1:]):
        a.end = b.start
    cuts[-1].end = beat_end
    report["total"] = beat_end
    report["audio_offset"] = offset
    report["cuts"] = [_row(c) for c in cuts]
    return path, offset, beat_end, report, lead


def _row(c):
    return {"cut": c.cut_id, "template": c.template, "start": round(c.start, 3),
            "end": round(c.end, 3), "dur": round(c.end - c.start, 3),
            "speech_onset": None if c.speech_onset is None else round(c.speech_onset, 3),
            "trigger": c.trigger, "trigger_kana": c.trigger_kana, "method": c.sync_method}
