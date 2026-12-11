"""CLI:  python -m docu_video build --episode episodes/toshiba/episode.json --beat B1 --out output/pilot_beat1.mp4"""
import argparse
import json
from pathlib import Path

from .audio import probe_duration
from .config import RenderConfig
from .project import build_cuts, load_episode
from .render import find_bgm, render
from .sync import solve


def main():
    ap = argparse.ArgumentParser(prog="docu_video")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="Beat 単位でレンダリング")
    b.add_argument("--episode", required=True)
    b.add_argument("--beat", default="B1")
    b.add_argument("--out", required=True)
    b.add_argument("--fps", type=int, default=30)
    b.add_argument("--preset", default="medium")
    b.add_argument("--sync-only", action="store_true", help="同期結果だけ出してレンダリングしない")
    a = ap.parse_args()

    ep = load_episode(a.episode)
    root = Path(ep["_root"])
    cfg = RenderConfig(fps=a.fps, preset=a.preset)
    cuts, info = build_cuts(ep, a.beat)
    if not cuts:
        raise SystemExit(f"{a.beat} のカットが見つかりません")
    print(f"[input] script.json: {'OK' if info['script_found'] else 'MISSING'} / "
          f"audio_mapping.txt: {'OK' if info['mapping_found'] else 'MISSING'} / cuts: {len(cuts)}")
    audio, off, total, report, lead = solve(cuts, info, ep, a.beat, cfg)
    print(f"[sync] audio={report['audio_mode']} total={total:.2f}s asr={report.get('asr', False)}")
    for r in report["cuts"]:
        print(f"  {r['cut']:7s} {r['start']:7.2f} → {r['end']:7.2f} ({r['dur']:5.2f}s)  "
              f"onset={r['speech_onset']}  {r['method']}")
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    rep_path = out.with_name(out.stem + "_report.json")
    if a.sync_only:
        rep_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        return
    bgm = find_bgm(root / ep["bgm_dir"])
    ctx = {"root": root, "broll_dir": root / ep["broll_dir"], "fps": cfg.fps}
    res = render(cuts, total, out, ctx, cfg, audio=audio, audio_offset=off, bgm=bgm, audio_delay=lead,
                 onsets=report.get("speech_onsets"))
    report.update(res)
    report["bgm"] = str(bgm) if bgm else None
    report["output"] = str(out)
    report["output_duration"] = round(probe_duration(out), 3)
    report["missing_narration"] = [c.cut_id for c in cuts if not c.narration]
    rep_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\n=== SUMMARY ===")
    print(f"output        : {out}  ({report['output_duration']:.2f}s, {cfg.width}x{cfg.height} {cfg.fps}fps)")
    print(f"audio         : {report['audio_mode']}  {report['audio_path'] or '(none → silent)'}")
    print(f"cuts          : {len(cuts)}  ({', '.join(c.cut_id for c in cuts)})")
    print(f"placeholders  : {res['placeholders'] or 'none'}")
    print(f"no narration  : {report['missing_narration'] or 'none'}")
    print(f"bgm           : {report['bgm'] or 'none'}")
    print(f"render time   : {res['render_sec']}s   report: {rep_path}")


if __name__ == "__main__":
    main()
