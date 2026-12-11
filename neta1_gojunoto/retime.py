#!/usr/bin/env python3
"""ナレーションの無音検出から beat / shot の境界を取り直し、script.json と audio_mapping.txt を書き出す。

  python3 retime.py            # script_original.json -> script.json, audio_mapping.txt
"""
import json, re, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NARR = ROOT / "audio" / "narration_neta1.wav"
LEAD = 0.20          # 発話開始の何秒前でカットするか
SENTENCE_GAP = 0.50  # これ以上の無音を「文の切れ目」とみなす（読点の間は 0.3〜0.45 秒程度）


def silences(path):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af",
                          "silencedetect=noise=-35dB:d=0.18", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    return list(zip(st, en))


def dur(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", str(path)]).decode())


def r2(x):
    return round(x + 1e-9, 2)


def main():
    src = json.loads((ROOT / "script_original.json").read_text())
    total = dur(NARR)
    sil = silences(NARR)
    gaps = [(s, e) for s, e in sil if e - s >= SENTENCE_GAP and s > 0.5 and e < total - 0.3]
    # 元台本の目安境界に一番近い「長めの無音」を文末として採用
    ends = [min(gaps, key=lambda g: abs(g[1] - b["end"])) for b in src["beat_boundaries"][:-1]]
    assert len(set(ends)) == 6 and ends == sorted(ends), ends
    bounds = [0.0] + [r2(e - LEAD) for s, e in ends] + [r2(total)]

    def silence_in(a, b):
        return [(s, e) for s, e in sil if a < s and e < b]

    # 各ビート内の A/B 分割点。指定がなければ元台本の比率で按分
    split_at_pause = {3: "しかも", 6: None}
    out_beats, shots = [], []
    by_beat = {}
    for sh in src["shots"]:
        by_beat.setdefault(sh["beat"], []).append(sh)
    for b in src["beat_boundaries"]:
        n = b["beat"]
        bs, be = bounds[n - 1], bounds[n]
        out_beats.append({**b, "start": bs, "end": be})
        a, bb = by_beat[n]
        ratio = a["duration"] / (a["duration"] + bb["duration"])
        cut = r2(bs + (be - bs) * ratio)
        if n == 3:  # 「…心柱」。しかも…」の「しかも」直前で切る（B のテロップ『塔本体とは切り離されている』と合わせる）
            p = [x for x in silence_in(bs + 2, be) if x[1] - x[0] > 0.3][-1]
            cut = r2(p[1] - LEAD)
        for sh, (s, e) in ((a, (bs, cut)), (bb, (cut, be))):
            shots.append({**sh, "start": s, "end": e, "duration": r2(e - s), "narration": b["narration"]})

    sid = {s["id"]: s for s in shots}
    # 発話タイミングに合わせたテロップ位置（ショット先頭からの秒）
    # 「心柱」の発話 = 秘密は塔の中心を貫く柱 の後の短い間の直後
    b3 = sid["B3-A"]
    p = [x for x in silence_in(b3["start"] + 1.5, b3["end"]) if x[1] - x[0] < 0.3]
    if p:
        t = r2(p[0][1] - b3["start"])
        b3["telops"][0]["appear_at"] = t
        b3["graphics"][0]["appear_at"] = r2(t + 0.3)
    # 「高さ634m」の発話 = 「現役だ。」の後
    b6 = sid["B6-A"]
    p = [x for x in silence_in(out_beats[5]["start"] + 0.5, out_beats[5]["end"]) if x[1] - x[0] > 0.5]
    if p and p[0][1] < b6["end"]:
        b6["telops"][0]["appear_at"] = r2(p[0][1] - b6["start"])

    dst = {**src}
    dst["audio"] = {**src["audio"], "narration": "audio/narration_neta1.wav", "narration_duration": r2(total)}
    dst["output"] = {**src["output"], "duration": r2(total)}
    dst["timing_note"] = ("retime.py でナレーションの無音検出から取り直したタイミング（文末無音の終わり-{:.2f}秒でカット）。"
                          "元の目安は script_original.json。".format(LEAD))
    dst["beat_boundaries"] = out_beats
    dst["shots"] = shots
    (ROOT / "script.json").write_text(json.dumps(dst, ensure_ascii=False, indent=2) + "\n")

    # ---- audio_mapping.txt（SE はショット先頭からの相対位置を保って再配置）
    S = sid
    se = [  # time, shot, file, desc, vol, duration
        (S["B1-A"]["start"], "B1-A", "se/earth_rumble_boom.wav", "地鳴り＋ドーンという低音", -6, f'{S["B1-A"]["duration"]:.2f}'),
        (S["B1-B"]["start"], "B1-B", "se/wood_creak.wav", "木がきしむギシギシ", -10, f'{S["B1-B"]["duration"]:.2f}'),
        (S["B2-A"]["start"], "B2-A", "se/rumble_fadeout.wav", "揺れ音を1.0秒でフェードアウト→静寂", -10, "1.00"),
        (S["B2-A"]["start"] + 0.6, "B2-A", "se/birds_soft.wav", "小さく鳥の声", -22, f'until {S["B2-B"]["end"]:.2f}'),
        (S["B3-A"]["start"] + S["B3-A"]["telops"][0]["appear_at"], "B3-A", "se/discover_ping.wav",
         "ピコン（心柱テロップの出現に合わせる）", -8, "0.50"),
        (S["B4-A"]["start"], "B4-A", "se/sway_rumble_low.wav", "揺れSE再開（弱め）", -14, f'until {S["B4-B"]["end"]:.2f}'),
        (S["B5-B"]["start"] + 0.3, "B5-B", "se/soft_whoosh_decay.wav", "揺れが吸収されるフワッという減衰音", -10, "1.20"),
        (S["B6-B"]["start"], "B6-B", "se/city_ambience.wav", "街の環境音を薄く", -24, f'until {S["B6-B"]["end"]:.2f}'),
        (S["B7-B"]["start"] + 1.5, "B7-B", "se/ending_reverb_tail.wav", "ラストの余韻", -12, f"until {total:.2f}"),
    ]
    L = ["# audio_mapping.txt  ネタ①（五重塔）  ※retime.py が生成",
         f"# ナレーション: audio/narration_neta1.wav（{total:.2f}秒）",
         "# 時間は秒。ナレーションの無音検出で取り直した実測タイミングです（元の目安は script_original.json）。",
         "", "[NARRATION]", "file=audio/narration_neta1.wav", "start=0.00", "volume_db=0",
         "ducking=SEはナレーション発話中 -6dB 追加で下げる", "", "[SHOT_CUTS]",
         "# shot_id, start, end, duration, beat, narration"]
    L += [f'{s["id"]}, {s["start"]:.2f}, {s["end"]:.2f}, {s["duration"]:.2f}, beat{s["beat"]}, {s["narration"]}' for s in shots]
    L += ["", "[BEAT_BOUNDARIES]", "# beat, start, end, narration"]
    L += [f'beat{b["beat"]}, {b["start"]:.2f}, {b["end"]:.2f}, {b["narration"]}' for b in out_beats]
    L += ["", "[SE]", "# time, shot_id, file, description, volume_db, duration(秒 / until X=X秒まで)"]
    L += [f"{t:.2f}, {sh}, {f}, {d}, {v}, {du}" for t, sh, f, d, v, du in se]
    L += ["", "[NOTES]",
          "- se/ に同名の wav を置けばそれが使われます。無いものは build.py が簡易合成して se/ に書き出します。",
          "- テロップや図解の出現タイミングは script.json の appear_at（ショット開始からの秒数）を参照。",
          "- BGMは未指定。"]
    (ROOT / "audio_mapping.txt").write_text("\n".join(L) + "\n")

    for b in out_beats:
        print(f'beat{b["beat"]}: {b["start"]:6.2f} - {b["end"]:6.2f}')
    for s in shots:
        print(f'  {s["id"]}: {s["start"]:6.2f} - {s["end"]:6.2f} ({s["duration"]:.2f})',
              [(t["text"], t["appear_at"]) for t in s["telops"]])


if __name__ == "__main__":
    main()
