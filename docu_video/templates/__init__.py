"""カットテンプレートのレジストリ.

新しい図解（対比表・4条件カード・円グラフ等）を追加するときは:
  1. templates/<name>.py に Template を継承したクラスを書き @register("<name>") を付ける
  2. 下の import 一覧に追加
  3. episodes/<ep>/visuals_bN.json で "template": "<name>" と params を指定
"""
from .base import REGISTRY, Template, register, create  # noqa: F401
from . import placeholder, title_card, timeline_rewind, broll, stacked_bar, year_arrow  # noqa: F401,E402
