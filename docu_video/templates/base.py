from ..draw import background

REGISTRY = {}


def register(name):
    def deco(cls):
        cls.name = name
        REGISTRY[name] = cls
        return cls
    return deco


class Template:
    """1 カット分の映像を時刻 t（カット内秒）から生成する.

    frame(t, dur) は字幕を含まない 1920x1080 RGB の PIL.Image を返す。
    図解は字幕帯と重ならないよう y < 860 に収めること。
    """
    name = "base"
    bg = "navy"

    def __init__(self, cut, ctx):
        self.cut = cut
        self.ctx = ctx
        self.p = dict(cut.params)

    def frame(self, t, dur):
        raise NotImplementedError

    def base(self):
        return background(self.bg).copy()

    def close(self):
        pass

    # プレースホルダー判定（報告用）
    is_placeholder = False


def create(cut, ctx):
    cls = REGISTRY.get(cut.template)
    if cls is None:
        from .placeholder import Placeholder
        t = Placeholder(cut, ctx, reason=f"未実装テンプレート: {cut.template}")
        return t
    return cls(cut, ctx)
