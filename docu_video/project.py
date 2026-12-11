"""入力（script.json / audio_mapping.txt / エピソード演出定義）の読み込み.

script.json と audio_mapping.txt はフォーマットの揺れに強いよう寛容にパースする。
"""
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

CUT_ID_RE = re.compile(r"\b(B\d+_\d{2,3})\b")
TC_RE = re.compile(r"(?<![\d.])(\d{1,2}:\d{2}(?::\d{2})?(?:[.,]\d+)?|\d+(?:\.\d+)?\s*(?:s|秒|sec))(?![\d])")


@dataclass
class Cut:
    cut_id: str
    beat: str
    kind: str = "diagram"                 # diagram / broll
    narration: str = ""
    est_dur: float = 0.0
    template: str = "placeholder"
    params: dict = field(default_factory=dict)
    trigger: str = ""                     # 切替トリガー（漢字表記）
    trigger_kana: str = ""                # 冒頭フレーズ（音声・かな）
    tc_hint: float | None = None          # audio_mapping.txt のタイムコード
    raw: dict = field(default_factory=dict)
    # 同期後に埋まる
    start: float = 0.0
    end: float = 0.0
    speech_onset: float | None = None
    sync_method: str = ""


def parse_tc(s):
    s = s.strip().replace(",", ".")
    m = re.match(r"^(\d+(?:\.\d+)?)\s*(?:s|秒|sec)$", s)
    if m:
        return float(m.group(1))
    parts = s.split(":")
    v = 0.0
    for p in parts:
        v = v * 60 + float(p)
    return v


def _first(d, *keys, default=None):
    for k in keys:
        if k in d and d[k] not in (None, ""):
            return d[k]
    return default


def _kind(v):
    v = str(v or "").lower()
    if any(k in v for k in ("broll", "b-roll", "b_roll", "実写", "footage", "video", "live")):
        return "broll"
    return "diagram"


def load_script(path):
    """script.json → {cut_id: dict}。リスト / {"cuts": [...]} / {"beats": [{"cuts": [...]}]} に対応."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    rows = []

    def walk(o):
        if isinstance(o, list):
            for x in o:
                walk(x)
        elif isinstance(o, dict):
            cid = _first(o, "scene_id", "cut_id", "id", "cut", "cutId")
            if isinstance(cid, str) and CUT_ID_RE.fullmatch(cid):
                rows.append(o)
            else:
                for v in o.values():
                    if isinstance(v, (list, dict)):
                        walk(v)

    walk(data)
    out = {}
    for r in rows:
        cid = _first(r, "scene_id", "cut_id", "id", "cut", "cutId")
        out[cid] = r
    return out


def load_audio_mapping(path):
    """audio_mapping.txt → {cut_id: {"trigger": str, "tc": float|None}}.

    1行に「カットID」「タイムコード（任意）」「冒頭フレーズ」が含まれていれば形式は問わない。
    フレーズは「」/『』/"" で囲まれていればそれを、なければ残りの文字列を使う。
    """
    out = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        m = CUT_ID_RE.search(line)
        if not m:
            continue
        cid = m.group(1)
        rest = line[:m.start()] + " " + line[m.end():]
        tcs = TC_RE.findall(rest)
        tc = parse_tc(tcs[0]) if tcs else None
        q = re.search(r"[「『“\"]([^」』”\"]+)[」』”\"]", rest)
        if q:
            trig = q.group(1)
        else:
            trig = TC_RE.sub(" ", rest)
            trig = re.sub(r"[|\t,→\-–—:：>＞]+", " ", trig)
            trig = re.sub(r"(切替|トリガー|冒頭|フレーズ|開始|start|trigger)", " ", trig, flags=re.I)
            trig = trig.strip()
        kana = ""
        cols = [c.strip() for c in line.split("|")]
        if len(cols) >= 7:
            kana = cols[5]
        out[cid] = {"trigger": trig.strip(" 　…."), "tc": tc, "kana": kana}
    return out


def beat_of(cut_id):
    return cut_id.split("_")[0]


def build_cuts(episode, beat):
    """エピソード定義＋script.json＋audio_mapping.txt を合成して Cut のリストを返す."""
    root = Path(episode["_root"])
    script_path = root / episode["script"]
    mapping_path = root / episode["audio_mapping"]
    script = load_script(script_path) if script_path.exists() else {}
    mapping = load_audio_mapping(mapping_path) if mapping_path.exists() else {}
    visuals = episode.get("visuals", {})

    ids = sorted({c for c in list(script) + list(visuals) if beat_of(c) == beat},
                 key=lambda c: int(c.split("_")[1]))
    cuts = []
    for cid in ids:
        r = script.get(cid, {})
        v = visuals.get(cid, {})
        kind = _kind(_first(r, "visual_type", "type", "kind", "shot_type", "category",
                            default=v.get("kind")))
        cuts.append(Cut(
            cut_id=cid, beat=beat, kind=kind,
            narration=str(_first(r, "narration_text", "narration", "text", default="")),
            est_dur=float(_first(r, "estimated_duration_sec", "duration", default=v.get("est_dur", 0)) or 0),
            template=v.get("template", "broll" if kind == "broll" else "placeholder"),
            params=v.get("params", {}),
            trigger=mapping.get(cid, {}).get("trigger", ""),
            trigger_kana=mapping.get(cid, {}).get("kana", ""),
            tc_hint=mapping.get(cid, {}).get("tc"),
            raw=r,
        ))
    # 次の Beat の先頭カット（Beat 終端を決めるため）
    nxt = f"B{int(beat[1:]) + 1}"
    next_first = sorted([c for c in mapping if beat_of(c) == nxt], key=lambda c: int(c.split("_")[1]))
    info = {
        "script_found": script_path.exists(),
        "mapping_found": mapping_path.exists(),
        "next_beat_first": (next_first[0], mapping[next_first[0]]) if next_first else None,
    }
    return cuts, info


def load_episode(path):
    path = Path(path).resolve()
    ep = json.loads(path.read_text(encoding="utf-8"))
    ep["_root"] = str((path.parent / ep.get("root", ".")).resolve())
    vis = ep.get("visuals_files", [])
    ep["visuals"] = {}
    for vf in vis:
        ep["visuals"].update(json.loads((path.parent / vf).read_text(encoding="utf-8")))
    return ep
