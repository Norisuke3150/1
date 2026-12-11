"""フレーム生成 → ffmpeg（映像）→ 音声・BGM ミックス."""
import json
import subprocess
import time
from pathlib import Path

from PIL import Image

from . import subtitles
from .config import RenderConfig
from .draw import new_layer, flatten
from .templates import create

AUDIO_EXT = {".wav", ".mp3", ".m4a", ".aac", ".flac", ".ogg"}


def find_bgm(bgm_dir):
    d = Path(bgm_dir)
    if not d.exists():
        return None
    files = sorted(p for p in d.iterdir() if p.suffix.lower() in AUDIO_EXT)
    return files[0] if files else None


def build_subtitle_schedule(cuts, cfg, onsets=None):
    sched = []
    for c in cuts:
        chunks = subtitles.split_chunks(c.narration, cfg.subtitle_max_chars, cfg.subtitle_max_lines)
        t0 = c.speech_onset if c.speech_onset is not None else c.start + 0.2
        t0 = max(c.start, t0 - 0.05)
        t1 = c.end - 0.1
        for s, e, lines in subtitles.schedule(chunks, t0, t1, onsets):
            sched.append((s, e, lines))
    return sched


def render(cuts, total, out_path, ctx, cfg: RenderConfig, audio=None, audio_offset=0.0,
           bgm=None, log=print, audio_delay=0.0, onsets=None):
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_video = out_path.with_suffix(".video.mp4")
    fps = cfg.fps
    nframes = int(round(total * fps))
    sched = build_subtitle_schedule(cuts, cfg, onsets)

    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{cfg.width}x{cfg.height}", "-r", str(fps), "-i", "-",
         "-c:v", "libx264", "-preset", cfg.preset, "-crf", str(cfg.crf),
         "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(tmp_video)],
        stdin=subprocess.PIPE)

    templates = {}
    last_frame = {}
    placeholders = set()
    t_start = time.time()
    ci = 0
    for fi in range(nframes):
        t = fi / fps
        while ci < len(cuts) - 1 and t >= cuts[ci + 1].start:
            prev = cuts[ci]
            if prev.cut_id in templates:
                templates.pop(prev.cut_id).close()
            ci += 1
        c = cuts[ci]
        if c.cut_id not in templates:
            ctx2 = dict(ctx)
            templates[c.cut_id] = create(c, ctx2)
            if templates[c.cut_id].is_placeholder:
                placeholders.add(c.cut_id)
        lt = t - c.start
        img = templates[c.cut_id].frame(lt, c.end - c.start)
        # クロスフェード（直前カットの最終フレームから）
        if ci > 0 and lt < cfg.transition_sec and cuts[ci - 1].cut_id in last_frame:
            k = lt / cfg.transition_sec
            img = Image.blend(last_frame[cuts[ci - 1].cut_id], img, k)
        last_frame[c.cut_id] = img
        # 字幕
        L = None
        for s, e, lines in sched:
            if s <= t < e:
                a = min(1.0, (t - s) / 0.15, (e - t) / 0.15)
                L = new_layer()
                subtitles.render(L, lines, a, cfg.subtitle_font_px)
                break
        if L is not None:
            img = flatten(img, L)
        ff.stdin.write(img.tobytes())
        if fi % (fps * 5) == 0:
            log(f"  frame {fi}/{nframes}  ({t:5.1f}s)  {c.cut_id}  elapsed {time.time() - t_start:5.1f}s")
    for tp in templates.values():
        tp.close()
    ff.stdin.close()
    if ff.wait() != 0:
        raise RuntimeError("ffmpeg video encode failed")

    # 音声: ナレーション（無ければ無音）＋ BGM(-25dB)
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(tmp_video)]
    if audio:
        cmd += ["-ss", f"{audio_offset:.3f}", "-t", f"{max(0.1, total - audio_delay):.3f}", "-i", str(audio)]
    else:
        cmd += ["-f", "lavfi", "-t", f"{total:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
    dl = int(round(audio_delay * 1000))
    filters = [f"[1:a]aresample=48000,aformat=channel_layouts=stereo,adelay={dl}|{dl},apad[nar]"]
    mix = "[nar]"
    if bgm:
        cmd += ["-stream_loop", "-1", "-i", str(bgm)]
        fo = max(0.0, total - 2.0)
        filters.append(f"[2:a]aresample=48000,aformat=channel_layouts=stereo,volume={cfg.bgm_db}dB,"
                       f"atrim=0:{total:.3f},afade=t=in:d=1.5,afade=t=out:st={fo:.3f}:d=2[bgm]")
        filters.append("[nar][bgm]amix=inputs=2:normalize=0:duration=first[mix]")
        mix = "[mix]"
    filters.append(f"{mix}atrim=0:{total:.3f}[aout]")
    cmd += ["-filter_complex", ";".join(filters), "-map", "0:v", "-map", "[aout]",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}",
            "-movflags", "+faststart", str(out_path)]
    subprocess.run(cmd, check=True)
    tmp_video.unlink(missing_ok=True)
    return {"frames": nframes, "render_sec": round(time.time() - t_start, 1),
            "placeholders": sorted(placeholders), "subtitle_chunks": len(sched)}
