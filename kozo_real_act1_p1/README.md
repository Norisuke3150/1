# 構造PRESS 第2話 Act 1 Part 1 実写ドキュメンタリー版（約95秒）
必要: Python 3 (opencv-python-headless numpy pillow pymupdf) / ffmpeg / Shippori Mincho (Medium, SemiBold の ttf)

素材はリポジトリに含めない。写真は `IMG/01.jpg`〜`10.jpg`（番号は依頼書の #1〜#10、入手先は CREDITS.txt）。

    python3 audio.py ナレ.wav 04_mystery_Hidden_Truth.mp3 WORK
    python3 render.py IMG マスタープラン.pdf FONTS WORK        # --stills 10,60 out.jpg で静止画確認
    bash finish.sh WORK OUT

- `scenes.py` カット表・テロップ・紙面 / `lib.py` カメラワーク・グレーディング・68棟グリッド / `timeline.py` 音声との対応と棟の配置
- 「0回」の根拠: PDF全106ページのテキスト層に「おやさと」「やかた」は0件。文字が画像のページ(2頁と各地図)は目視でも確認。
- 棟の配置26のうち4棟(東右第2・第3、西右第4、南右第1)は並びからの推定。
