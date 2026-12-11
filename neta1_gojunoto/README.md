# ネタ①（五重塔）ショート ビルド一式

## 1. Google Flow のクリップを置く（9:16）
生成した動画を、下の名前で `clips/` に置いてください（長さは5秒以上あれば十分です。8秒のままでかまいません）。

| プロンプト | ショット | ファイル名 | 使う尺 |
|---|---|---|---|
| [01] | B1-A | `clips/neta1_b1_a.mp4` | 2.50s |
| [02] | B1-B | `clips/neta1_b1_b.mp4` | 2.01s |
| [03] | B2-A | `clips/neta1_b2_a.mp4` | 2.61s |
| [04] | B2-B | `clips/neta1_b2_b.mp4` | 2.09s |
| [05] | B3-A | `clips/neta1_b3_a.mp4` | 4.80s |
| [06] | B3-B | `clips/neta1_b3_b.mp4` | 2.55s |
| [07] | B4-A | `clips/neta1_b4_a.mp4` | 2.79s |
| [08] | B4-B | `clips/neta1_b4_b.mp4` | 2.77s |
| [09] | B5-A | `clips/neta1_b5_a.mp4` | 2.49s |
| [10] | B5-B | `clips/neta1_b5_b.mp4` | 2.79s（ディゾルブ分 +0.3s） |
| [11] | B6-A | `clips/neta1_b6_a.mp4` | 3.11s |
| [12] | B6-B | `clips/neta1_b6_b.mp4` | 2.51s |
| [13] | B7-A | `clips/neta1_b7_a.mp4` | 2.63s |
| [14] | B7-B | `clips/neta1_b7_b.mp4` | 2.64s |

クリップは先頭から切り出します。尺が足りないときは静止画で延ばさず、スローにして合わせます。

## 2. ビルド
```
python3 retime.py   # 任意。ナレーションの無音位置から script.json / audio_mapping.txt を作り直す
python3 build.py    # → out/neta1_final.mp4（1080x1920 30fps）と out/neta1_final_確認用.mp4（720p）
```
- まだ置いていないクリップは、ショットIDを書いた仮映像で埋まります。
- `se/*.wav` は簡易合成した効果音です。同じ名前で本物の素材に差し替えると、そちらが使われます。
- 必要なもの: ffmpeg, Python 3 + numpy, Pillow, scipy, opencv-python-headless。フォント（Noto Sans CJK JP Black）は無ければ自動で取得します。
- 元の台本の目安タイミングは `script_original.json` に残してあります。
