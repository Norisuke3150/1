# -*- coding: utf-8 -*-
import json, math, os
from lib import *
from morning import *

ASR = json.load(open(os.environ['EP05_ASR']))
OP_END = 6.0          # first 6 s of Part 1 = new OP (voice runs underneath)


def KW(clip, s, nth=0):
    txt, times = '', []
    for ch in ASR[clip]['chunks']:
        for tok, ts in zip(ch['tokens'], ch['ts']):
            times += [ts] * len(tok)
            txt += tok
    i = -1
    for _ in range(nth + 1):
        i = txt.find(s, i + 1)
        if i < 0:
            raise KeyError(f'{clip}: {s}')
    return times[i]


PARTS = []
SFX = {}   # clip -> [(t, kind)]


def part(clip, heading, sub):
    def deco(fn):
        PARTS.append(dict(clip=clip, heading=heading, sub=sub, draw=fn))
        return fn
    return deco


def bed(c, cam, st, t, box=PANEL):
    c.clipped(box, lambda s: room(s, cam, st, t), bg=room_bg(st.get('light', 0.0)))


def dtag(c, x, y, s, size=32, anchor='lm', a=1.0, col=PAPER, tc=INK, bg=INK):
    """filled tag for use on the dark panel"""
    if a <= 0:
        return
    w = c.textw(s, size) + 36
    x0 = x if anchor == 'lm' else (x - w / 2 if anchor == 'mm' else x - w)
    c.rect(x0, y - size * 0.85, x0 + w, y + size * 0.85, fill=mix(bg, col, a), r=10)
    c.text(x0 + w / 2, y, s, size, tc, 'mm', True, a=a, bg=col)


def box(c, x0, y0, x1, y1, a=1.0, col=INK, w=3, fill=None):
    if a <= 0:
        return
    c.rect(x0, y0, x1, y1, fill=mix(PAPER, fill, a) if fill else None, outline=mix(PAPER, col, a), w=w, r=16)


def flow(c, items, y, a_list, size=34, h=110, gap=70, x0=None, hl=None):
    ws = [max(c.textw(l1, size), c.textw(l2, size * 0.72)) + 60 for l1, l2 in items]
    total = sum(ws) + gap * (len(items) - 1)
    x = x0 if x0 is not None else (W - total) / 2
    for i, ((l1, l2), w) in enumerate(zip(items, ws)):
        a = a_list[i]
        if a > 0:
            on = (hl == i)
            c.rect(x, y - h / 2, x + w, y + h / 2, fill=mix(PAPER, TEAL, a) if on else None, outline=mix(PAPER, TEAL if on else INK, a), w=4, r=18)
            tc = PAPER if on else INK
            bg = TEAL if on else PAPER
            if l2:
                c.text(x + w / 2, y - h * 0.16, l1, size, tc, 'mm', True, a=a, bg=bg)
                c.text(x + w / 2, y + h * 0.24, l2, size * 0.72, tc, 'mm', False, a=a, bg=bg)
            else:
                c.text(x + w / 2, y, l1, size, tc, 'mm', True, a=a, bg=bg)
            if i < len(items) - 1 and a_list[i + 1] > 0:
                c.arrow([(x + w + 10, y), (x + w + gap - 10, y)], mix(PAPER, INK, a_list[i + 1]), 5, 20)
        x += w + gap


def gauge(c, cx, cy, r, val, vmax, label, unit, bg=PAPER, col=INK, hl=MUST, a=1.0, sub=None, nticks=30, major=5):
    """instrument dial, needle from -120deg to +120deg"""
    if a <= 0:
        return
    fg = mix(bg, col, a)
    c.arc(cx, cy, r, 150, 390, fg, 3)
    for i in range(nticks + 1):
        ang = math.radians(150 + 240 * i / nticks)
        r0 = r * (0.80 if i % major == 0 else 0.88)
        c.line([(cx + math.cos(ang) * r0, cy + math.sin(ang) * r0), (cx + math.cos(ang) * r * 0.97, cy + math.sin(ang) * r * 0.97)],
               fg, 3 if i % major == 0 else 1.6)
    for i in range(0, nticks + 1, major):
        ang = math.radians(150 + 240 * i / nticks)
        v = vmax * i / nticks
        c.text(cx + math.cos(ang) * r * 0.64, cy + math.sin(ang) * r * 0.64, f'{v:g}', max(16, r * 0.13), col, 'mm', False, a=a, bg=bg, reg=False)
    p = max(0.0, min(1.0, val / vmax))
    if p > 0:
        c.arc(cx, cy, r * 1.08, 150, 150 + 240 * p, mix(bg, hl, a), 6)
    ang = math.radians(150 + 240 * p)
    c.line([(cx, cy), (cx + math.cos(ang) * r * 0.78, cy + math.sin(ang) * r * 0.78)], mix(bg, hl, a), 5)
    c.circle(cx, cy, 9, fill=mix(bg, hl, a))
    c.text(cx, cy + r * 0.42, label, max(22, r * 0.16), col, 'mm', True, a=a, bg=bg)
    if sub:
        c.text(cx, cy + r * 0.62, sub, max(18, r * 0.12), col, 'mm', False, a=a, bg=bg, reg=False)


def card3(c, t, title, src, steps, times, note=None, note_t=None, idx=None, x0=160, x1=1760, top=190):
    """research card: ①条件 → ②結果 → ③当てはまる範囲 (each revealed at its time)"""
    a = P(t, times[0] - 0.4, 0.5)
    c.text(x0, top + 16, '研究カード' + (f'  {idx}' if idx else ''), 28, MUST, 'lm', True, a=a)
    c.text(x0, top + 66, title, 38, TEAL, 'lm', True, a=a, maxw=1600)
    if src:
        c.text(x1, top + 66, src, 26, INK, 'rm', False, a=a)
    heads = ['① 条件', '② 結果', '③ 当てはまる範囲']
    ys = [top + 150, top + 330, top + 510]
    for i in range(3):
        ai = P(t, times[i] - 0.3, 0.5)
        if ai <= 0:
            continue
        y = ys[i]
        last = (i == 2)
        c.rect(x0, y, x1, y + 160, fill=mix(PAPER, MUST, 0.12 * ai) if last else None,
               outline=mix(PAPER, MUST if last else (TEAL if i == 1 else INK), ai), w=4 if i == 1 else 3, r=14)
        c.text(x0 + 30, y + 40, heads[i], 30, TEAL if i == 1 else INK, 'lm', True, a=ai)
        for j, ln in enumerate(steps[i]):
            c.text(x0 + 30, y + 92 + j * 46, ln, 32 if j == 0 else 28, INK, 'lm', j == 0, a=ai, maxw=x1 - x0 - 60)
        if i < 2 and P(t, times[i + 1] - 0.3, 0) >= 1:
            c.arrow([(x0 + 80, y + 160), (x0 + 80, ys[i + 1] - 2)], TEAL, 4, 14)


# ---------------- OP (first 6 s) ----------------
def op_card(c, t):
    c.rect(0, 0, W, H, fill=INK)
    a = P(t, 0.15, 0.6)
    c.text(170, 520, '目が覚めて、', 92, PAPER, 'lm', 'serif', a=a, bg=INK)
    c.text(170, 650, 'まず何をする？', 92, PAPER, 'lm', 'serif', a=P(t, 1.2, 0.6), bg=INK)
    c.rect(176, 712, 176 + 120 * P(t, 1.8, 0.6), 718, fill=MUST)
    c.text(1830, 96, LECTURE, 56, MUST, 'rm', 'serif', a=P(t, 0.3, 0.5), bg=INK, zone='h')
    # thin dial on the right: one sweep (sunrise of the instrument)
    cx, cy, r = 1380, 560, 300
    fg = mix(INK, PAPER, 0.55)
    for i in range(121):
        ang = math.radians(-210 + 240 * i / 120)
        on = i / 120 <= L(t, 0.5, 4.5)
        r0 = r * (0.86 if i % 10 == 0 else 0.93)
        c.line([(cx + math.cos(ang) * r0, cy + math.sin(ang) * r0), (cx + math.cos(ang) * r, cy + math.sin(ang) * r)],
               MUST if on and i % 10 == 0 else fg, 3 if i % 10 == 0 else 1.4)
    ang = math.radians(-210 + 240 * L(t, 0.5, 4.5))
    c.line([(cx, cy), (cx + math.cos(ang) * r * 0.78, cy + math.sin(ang) * r * 0.78)], MUST, 5)
    c.circle(cx, cy, 10, fill=MUST)
    c.text(cx, cy + 120, '朝の最初の三十分', 34, PAPER, 'mm', 'serif', a=P(t, 2.4, 0.6), bg=INK)
    c.text(170, 330, '脳科学の習慣チャンネル  第5講', 30, mix(INK, PAPER, 0.7), 'lm', True, a=a, bg=INK)


# ---------------- Part 1 ----------------
@part('ep05_p01.wav', '起き抜けの三十分が 一日の調子を決める', '布団の中の三十分で 朝の余裕が消えていく')
def p01(c, t):
    clip = 'ep05_p01.wav'
    if t < OP_END:
        op_card(c, t)
        return dict(ha=0, sa=0, lec=False, base=False)
    t_stop = KW(clip, '止め') - 0.5
    t_look = KW(clip, '覗き込む') - 0.6
    t_feed = KW(clip, 'ニュース') - 0.3
    t_30 = KW(clip, '時計を見た')
    t_jump = KW(clip, '慌てて') - 0.2
    t_mug = KW(clip, 'マグカップ') - 0.6
    t_q = KW(clip, '置き抜け') - 0.2
    st = dict(light=0.0, dawn=0.18, cur=0.0, in_bed=True, eyes='open', phone_at='night', screen='alarm',
              ring=1.0 - P(t, t_stop + 0.3, 0.2), water=0.0)
    cam = WIDE
    # reach & stop alarm on the nightstand
    pr = P(t, OP_END + 0.2, 1.0) * (1 - P(t, t_stop + 0.6, 0.6))
    if pr > 0:
        st['hand'] = lerpp((SHOULDER[0] - 40, SHOULDER[1] + 10), (PHONE_NIGHT[0] + 22, PHONE_NIGHT[1] + 10), pr)
    if P(t, t_stop + 0.3, 0) >= 1:
        st['screen'] = 'stopped'
    pl = P(t, t_look - 0.2, 0.9)
    if pl > 0:
        st['phone_at'] = lerpp(PHONE_NIGHT, PHONE_HELD, pl) if pl < 1 else 'held'
        pos = lerpp(PHONE_NIGHT, PHONE_HELD, pl)
        st['hand'] = (pos[0] + 22, pos[1] + 30)
        st['screen'] = 'feed' if P(t, t_feed, 0) >= 1 else 'stopped'
    if t >= t_jump:
        cam = WIDE
        pj = P(t, t_jump, 0.6)
        st.update(in_bed=False, phone_at='night', screen='off', ring=0, hand=None)
        x = lerp(STAND_BED, STAND_TABLE, P(t, t_jump + 0.6, 2.6))
        st['fig_x'] = x
        st['fig_walk'] = (x - STAND_BED) / 30 if x < STAND_TABLE - 1 else None
        if P(t, t_mug, 0.6) > 0:
            st['fig_hand'] = lerpp((x + 42, FLOOR - 150), (MUG[0] - 20, MUG[1] + 4), P(t, t_mug, 0.6))
    bed(c, cam, st, t)
    # time gauge: 30 minutes melt in the futon (instrument motif)
    if t_feed - 0.4 <= t < t_jump:
        a = P(t, t_feed - 0.4, 0.5)
        v = 30 * P(t, t_feed, t_30 - t_feed)
        c.rect(1480, PY0 + 20, 1840, PY0 + 340, fill=mix(INK, PAPER, 0.96 * a), r=18)
        gauge(c, 1660, PY0 + 180, 125, v, 30, '布団の中', '経過（分）', a=a)
        if P(t, t_30, 0) >= 1:
            dtag(c, 1660, PY0 + 378, '30分経過', 30, 'mm', a=P(t, t_30, 0.4), col=MUST)
    return dict(ha=P(t, t_q, 0.6), sa=P(t, KW(clip, '30分') + 0.6, 0.5))


# ---------------- Part 2 ----------------
def ic_window(c, cx, cy, s, op, col, bg=PAPER):
    """window icon with a single curtain pulled to the right end by `op`"""
    c.rect(cx - 90 * s, cy - 100 * s, cx + 90 * s, cy + 100 * s, outline=col, w=4)
    c.line([(cx, cy - 100 * s), (cx, cy + 100 * s)], col, 3)
    c.line([(cx - 90 * s, cy), (cx + 90 * s, cy)], col, 3)
    c.line([(cx - 115 * s, cy - 116 * s), (cx + 115 * s, cy - 116 * s)], col, 4)
    x0 = lerp(cx - 108 * s, cx + 80 * s, op)
    c.rect(x0, cy - 112 * s, cx + 108 * s, cy + 112 * s, fill=mix(bg, TEAL, 0.85), outline=col, w=3, r=6)
    n = max(2, int((cx + 108 * s - x0) / (22 * s)))
    for i in range(1, n):
        xx = lerp(x0, cx + 108 * s, i / n)
        c.line([(xx, cy - 104 * s), (xx, cy + 104 * s)], mix(TEAL, INK, 0.4), 2)
    if op > 0.3:
        for i in range(3):
            y = cy - 50 * s + i * 50 * s
            c.line([(cx - 150 * s, y + 20 * s), (cx - 210 * s, y + 50 * s)], mix(bg, MUST, op), 5)


def ic_mug(c, cx, cy, s, water, col, bg=PAPER, steam=0.0, t=0.0):
    c.rect(cx - 60 * s, cy - 70 * s, cx + 60 * s, cy + 70 * s, outline=col, w=6, r=12)
    c.arc(cx + 62 * s, cy - 4 * s, 30 * s, 270, 90, col, 6)
    if water > 0:
        c.rect(cx - 48 * s, lerp(cy + 58 * s, cy - 40 * s, water), cx + 48 * s, cy + 58 * s, fill=mix(bg, TEAL, 0.9), r=8)
    if steam > 0:
        for i, dx in enumerate((-30, 0, 30)):
            ph = (t * 0.35 + i * 0.33) % 1.0
            REC.append(round(ph, 2))
            yb = cy - 90 * s - 100 * s * ph
            a = math.sin(math.pi * ph) * steam
            pts = [(cx + dx * s + 9 * s * math.sin((yb - j * 9) / 16.0 + i), yb - j * 9 * s) for j in range(8)]
            c.line(pts, mix(bg, INK, 0.7 * a), 4)


@part('ep05_p02.wav', 'まず変えるのは「カーテン」と「マグカップ」', '布団を出て光を浴び マグカップの水を一口飲む')
def p02(c, t):
    clip = 'ep05_p02.wav'
    t0 = KW(clip, '布団から') - 0.3
    t1 = KW(clip, 'カーテン') - 0.3
    t2 = KW(clip, 'マグカップ') - 0.3
    a0 = P(t, t0, 0.5)
    c.text(960, 215, '通知を開く前に', 36, MUST, 'mm', 'serif', a=a0)
    a1 = P(t, t1, 0.5)
    if a1 > 0:
        ic_window(c, 600, 500, 1.25, P(t, t1 + 0.5, 1.2), mix(PAPER, INK, a1))
        c.circle(380, 230 + 60, 30, fill=mix(PAPER, TEAL, a1))
        c.text(380, 290, '1', 34, PAPER, 'mm', True, bg=TEAL, reg=False)
        c.text(600, 720, 'カーテンを端まで引く', 40, INK, 'mm', True, a=a1)
        c.text(600, 780, '窓の光を浴びる', 30, INK, 'mm', False, a=a1)
    a2 = P(t, t2, 0.5)
    if a2 > 0:
        c.arrow([(860, 500), (1060, 500)], mix(PAPER, TEAL, a2), 6, 24)
        ic_mug(c, 1320, 520, 1.3, 0.75 * (1 - 0.35 * P(t, t2 + 1.5, 0.8)), mix(PAPER, INK, a2))
        c.circle(1100, 290, 30, fill=mix(PAPER, TEAL, a2))
        c.text(1100, 290, '2', 34, PAPER, 'mm', True, bg=TEAL, reg=False)
        c.text(1320, 720, '前夜に置いた水を一口', 40, INK, 'mm', True, a=a2)
        c.text(1320, 780, 'テーブルのマグカップ', 30, INK, 'mm', False, a=a2)


# ---------------- Part 3 ----------------
def person(c, x, y, s, col):
    c.circle(x, y - 46 * s, 16 * s, fill=col)
    c.rect(x - 20 * s, y - 26 * s, x + 20 * s, y + 30 * s, fill=col, r=12 * s)


def survey(c, a, idx, src, who, what, num, num_unit, vis):
    if a <= 0:
        return
    c.text(160, 200, f'調査 {idx}/3', 28, MUST, 'lm', True, a=a)
    c.text(160, 252, src, 36, TEAL, 'lm', True, a=a)
    box(c, 160, 300, 1760, 860, a)
    c.text(220, 420, num, 140, TEAL, 'lm', True, a=a)
    nx = 220 + c.textw(num, 140) + 20
    c.text(nx, 385, num_unit[0], 40, INK, 'lm', True, a=a)
    c.text(nx, 445, num_unit[1], 32, INK, 'lm', False, a=a)
    c.rect(220, 540, 1700, 543, fill=mix(PAPER, INK, 0.2 * a))
    c.rect(212, 578, 292, 622, fill=mix(PAPER, INK, a), r=8)
    c.text(252, 600, '対象', 28, PAPER, 'mm', True, a=a, bg=INK)
    c.text(316, 600, who, 34, INK, 'lm', True, a=a)
    c.rect(212, 650, 352, 694, fill=mix(PAPER, INK, a), r=8)
    c.text(282, 672, '測った内容', 26, PAPER, 'mm', True, a=a, bg=INK)
    c.text(376, 672, what, 32, INK, 'lm', False, a=a, maxw=600)
    vis(c, a)


@part('ep05_p03.wav', '睡眠と画面時間をめぐる実態', '睡眠不足と長時間の画面利用が 朝を重くする')
def p03(c, t):
    clip = 'ep05_p03.wav'
    t1, t2, t3 = KW(clip, 'クリーブランド') - 0.5, KW(clip, 'ニール') - 0.6, KW(clip, '心理学') - 0.5
    t4 = KW(clip, '睡眠不足のまま') - 0.3
    if t < t1:
        a = P(t, 0.3, 0.5)
        c.text(960, 470, 'あなただけの癖ではない', 56, INK, 'mm', 'serif', a=a)
        c.text(960, 570, '米国の研究機関・大学教材の整理から 1つずつ見ていきます', 34, INK, 'mm', False, a=P(t, KW(clip, 'まず') - 0.2, 0.5))
        return
    if t < t2:
        def v(c, a):
            for i in range(10):
                person(c, 1060 + i * 66, 470, 0.9, mix(PAPER, TEAL if i < 4 else mix(PAPER, INK, 0.35), a))
            c.text(1357, 540, '10人中およそ4人のイメージ', 24, INK, 'mm', False, a=a)
        survey(c, P(t, t1, 0.5), 1, 'クリーブランドクリニックが紹介した調査', '成人', '十分な睡眠をとるのに苦労している',
               'ほぼ40%', ('の成人', '睡眠に苦労'), v)
        return
    if t < t3:
        def v(c, a):
            gauge(c, 1340, 700, 140, 8.8 * P(t, t2 + 1.2, 1.2), 24, '1日24時間のうち', None, a=a, nticks=24, major=6)
        survey(c, P(t, t2, 0.5), 2, 'ニールセン等の調査をまとめた報告', '成人', '1日あたりの平均の画面時間',
               '約8.8', ('時間', '1日平均'), v)
        return
    if t < t4:
        a = P(t, t3, 0.5)
        c.text(160, 200, '調査 3/3', 28, MUST, 'lm', True, a=a)
        c.text(160, 252, '心理学の専門書', 36, TEAL, 'lm', True, a=a)
        box(c, 160, 300, 1760, 860, a)
        c.text(220, 430, '6時間未満', 120, TEAL, 'lm', True, a=a)
        c.text(220 + c.textw('6時間未満', 120) + 24, 410, 'の睡眠が', 40, INK, 'lm', True, a=a)
        c.text(220 + c.textw('6時間未満', 120) + 24, 466, '1晩だけでも', 40, INK, 'lm', True, a=a)
        pb = P(t, KW(clip, '翌日') - 0.3, 0.5)
        c.rect(220, 560, 1700, 563, fill=mix(PAPER, INK, 0.2 * a))
        c.text(220, 640, '翌日の明晰な思考力に影響が出る', 46, INK, 'lm', True, a=pb)
        c.text(220, 730, '※割合の数字ではなく、専門書による指摘', 26, INK, 'lm', False, a=pb)
        return
    st = dict(light=0.0, dawn=0.18, in_bed=True, eyes='open', phone_at='held', screen='feed')
    bed(c, WIDE, st, t)


# ---------------- Part 4 ----------------
@part('ep05_p04.wav', '網膜からの光が「脳の時計」を朝に合わせる', '朝の光が視交叉上核に届き 体温と覚醒が立ち上がる')
def p04(c, t):
    clip = 'ep05_p04.wav'
    tm = KW(clip, '人間の体') - 0.3
    th = KW(clip, '2013') - 0.4
    tw = KW(clip, '若年男性') - 0.6
    tr = KW(clip, 'つまり') - 0.2
    if t < tm:
        st = dict(light=0.0, dawn=0.3, cur=0.0, in_bed=True, eyes='open', phone_at='held', screen='feed')
        bed(c, WIDE, st, t)
        dtag(c, 120, PY0 + 60, '1つ目の鍵：目から入る朝の光', 34, a=P(t, KW(clip, '一つ目の鍵') - 0.2, 0.5), col=MUST)
        return
    if t < th:
        tag(c, 160, 205, '模式図', MUST, 30)
        ts = [KW(clip, '網膜'), KW(clip, '網膜') + 1.0, KW(clip, '思考作上隔'), KW(clip, '外の朝')]
        items = [('朝の光', '窓の外から'), ('網膜', '神経細胞が受け取る'), ('視交叉上核', '体内時計'), ('外の朝と同期', '')]
        flow(c, items, 470, [P(t, x - 0.3, 0.5) for x in ts], size=44, h=150, gap=70)
        pa = P(t, tm, 0.5)
        c.text(960, 660, '体には約24時間周期の概日リズムがある', 34, INK, 'mm', True, a=pa)
        return
    if t < tw:
        tt = [th, KW(clip, '勤務中'), KW(clip, '和らぐ') + 0.4]
        card3(c, t, 'Huang ら（2013）交替勤務の看護師の研究', '', [
            ['夜勤・交替勤務の女性看護師', '勤務中に明るい光を浴び、休憩時は暗さを確保'],
            ['不眠や気分の落ち込みが軽減した', ''],
            ['光源は人工の明るい光・時間帯は夜勤中', '朝の太陽光そのものを測った研究ではないが、光で体内時計を整える仕組みの裏付け'],
        ], tt, idx='1/2')
        return
    if t < tr:
        tt = [tw, KW(clip, '体温は早朝'), KW(clip, '示されています') + 0.3]
        card3(c, t, 'Waterhouse ら（2012）体温と覚醒の測定', '', [
            ['若年男性8名の体温を28時間測定', '光を当てる実験ではなく、1日の体温の変化を記録'],
            ['体温は早朝に最も低く、起床後から日中へ上昇', '覚醒度の高さと連動していた'],
            ['8名の小規模な測定で、朝型・夜型の個人差もある', '基礎的な目安として捉える'],
        ], tt, idx='2/2')
        return
    po = P(t, KW(clip, '窓辺') - 0.3, 1.6)
    st = dict(light=0.85 * po, dawn=0.9, cur=po, in_bed=False, fig_x=STAND_WIN - 40, phone_at='night', screen='off')
    if 0 < po < 1:
        st['fig_hand'] = (lerp(CUR_X0, CUR_X1 - CUR_OPEN_W, po) + 6, 300)
    bed(c, WIDE, st, t)


# ---------------- Part 5 ----------------
@part('ep05_p05.wav', '立ち上がりかけの脳に 水分不足と通知が重なる', '軽い脱水と朝の通知が 脳の判断力を削ってしまう')
def p05(c, t):
    clip = 'ep05_p05.wav'
    tv = KW(clip, 'さらに眠って') - 0.3
    tvt = KW(clip, 'バージニア') - 0.3
    tn = KW(clip, 'その立ち上がり') - 0.3
    tr = KW(clip, '冒頭の') - 0.3
    if t < tv:
        tag(c, 160, 205, '模式図', MUST, 30)
        a = P(t, KW(clip, '目が覚めた') - 0.3, 0.5)
        v = 4 + 10 * P(t, KW(clip, '目が覚めた'), 4) + 0.6 * math.sin(t * 1.3) * a
        gauge(c, 960, 520, 250, v, 30, '前頭前野の立ち上がり', '起動中（模式）', a=a, nticks=30, major=5)
        c.text(960, 830, '睡眠から覚醒へ切り替わる途中', 34, INK, 'mm', True, a=P(t, KW(clip, '途中') - 0.2, 0.5))
        return
    if t < tvt:
        a = P(t, tv, 0.5)
        tag(c, 160, 205, '模式図', MUST, 30)
        c.text(960, 330, '眠っている間も 呼吸や汗で水分を失う', 44, INK, 'mm', True, a=a)
        ic_mug(c, 960, 590, 1.4, 0.7 - 0.45 * P(t, tv + 0.6, 3.0), mix(PAPER, INK, a))
        return
    if t < tn:
        tt = [tvt, KW(clip, '認知パフォーマンス') - 0.4, KW(clip, '示されています') + 0.4]
        card3(c, t, 'バージニア工科大学の研究', '', [
            ['体重の1〜2%程度の軽度な脱水状態', ''],
            ['認知パフォーマンスが損なわれた', ''],
            ['睡眠中も水分を失うため、起床直後の水分補給が勧められる', '低下の度合いは条件によって異なる'],
        ], tt)
        return
    if t < tr:
        a = P(t, tn, 0.5)
        tag(c, 160, 205, '模式図', MUST, 30)
        drain = P(t, KW(clip, '次々と') - 0.2, 6.0)
        gauge(c, 560, 540, 230, 14 * (1 - 0.6 * drain), 30, '判断のエネルギー', '（模式）', a=a)
        qs = [('見る？', KW(clip, '見るか')), ('見ない？', KW(clip, '見ないか')), ('返信？', KW(clip, '変身')), ('後回し？', KW(clip, '後回し'))]
        for i, (s, tq) in enumerate(qs):
            ai = P(t, tq - 0.3, 0.4)
            if ai <= 0:
                continue
            x, y = 1080 + (i % 2) * 330, 380 + (i // 2) * 190
            c.rect(x, y - 54, x + 280, y + 54, fill=mix(PAPER, MUST, 0.18 * ai), outline=mix(PAPER, MUST, ai), w=4, r=26)
            c.text(x + 140, y, s, 42, INK, 'mm', True, a=ai)
        c.text(1245, 760, '小さな決断が次々と迫る', 34, INK, 'mm', True, a=P(t, KW(clip, '小さな決断') - 0.2, 0.5))
        return
    st = dict(light=0.0, dawn=0.25, in_bed=True, eyes='open', phone_at='held', screen='feed')
    bed(c, WIDE, st, t)
    a = P(t, tr, 0.5)
    c.rect(1480, PY0 + 20, 1840, PY0 + 340, fill=mix(INK, PAPER, 0.96 * a), r=18)
    gauge(c, 1660, PY0 + 180, 125, 30, 30, '布団の中', '経過（分）', a=a)


# ---------------- Part 6 ----------------
CU_NIGHT = (PHONE_NIGHT[0] + 60, PHONE_NIGHT[1], 3.4)
CU_SHELF = (PHONE_SHELF[0], PHONE_SHELF[1] - 10, 3.4)
CU_WIN = (1290, 300, 1.9)
CU_MUG = (MUG[0], MUG[1] - 30, 3.4)


@part('ep05_p06.wav', '「布団から出てすぐ」の動線を書き換える', 'スマホを遠くへ置き 起きてすぐ光と水へ繋ぐ')
def p06(c, t):
    clip = 'ep05_p06.wav'
    t_room = KW(clip, '先ほどの朝') - 0.3
    t_reach = KW(clip, '手が伸び') - 0.8
    t_rew = KW(clip, '巻き戻') - 0.2
    t_cond = KW(clip, '変える条件') - 0.1
    t_night = KW(clip, '前の晩') - 0.2
    t_cupw = KW(clip, '水を入れた') - 0.2
    t_morn = KW(clip, '翌朝') - 0.2
    t_stop = KW(clip, '止める') + 0.2
    t_walk = KW(clip, 'そのまま窓辺') - 0.2
    t_cur = KW(clip, '端まで引') - 0.4
    t_mug = KW(clip, 'そしてテーブル') - 0.2
    t_sip = KW(clip, '水を一口') - 0.1
    t_card = KW(clip, 'ウェンディ') - 0.2
    t_back = KW(clip, '布団から出た直後') - 0.2
    t_set = t_sip + 1.3
    SFX.setdefault(clip, [(t_stop + 0.15, 'beep'), (t_cur + 0.35, 'swish'), (t_set, 'thud')])
    if t < t_room:
        a = P(t, 0.3, 0.5)
        c.text(960, 430, '実践 1 / 3', 34, MUST, 'mm', True, a=a)
        c.text(960, 520, '目覚めた直後の「最初の1動作」', 56, INK, 'mm', 'serif', a=a)
        return
    if t_card <= t < t_back:
        a = P(t, t_card, 0.5)
        c.text(160, 205, '研究データ', 28, MUST, 'lm', True, a=a)
        c.text(160, 258, 'ウェンディ・ウッド教授らの研究', 36, TEAL, 'lm', True, a=a)
        box(c, 160, 300, 1760, 860, a)
        c.text(220, 470, '約43%', 170, TEAL, 'lm', True, a=a)
        c.text(820, 420, 'ほぼ毎日・同じ場所で', 40, INK, 'lm', True, a=a)
        c.text(820, 490, '行われていた割合（平均）', 40, INK, 'lm', True, a=a)
        c.rect(212, 640, 292, 684, fill=mix(PAPER, INK, a), r=8)
        c.text(252, 662, '対象', 28, PAPER, 'mm', True, a=a, bg=INK)
        c.text(316, 662, '行動日記で報告された日常の行動', 34, INK, 'lm', True, a=a)
        c.text(220, 760, '場所と順番が決まっていると、行動は考える前に始まりやすい', 30, INK, 'lm', False, a=a)
        return
    if t >= t_back:
        st = dict(light=0.85, dawn=0.95, cur=1.0, in_bed=False, fig_x=STAND_TABLE, phone_at='shelf', screen='off', water=0.55)
        bed(c, WIDE, st, t)
        dtag(c, 120, PY0 + 60, 'After：起きてすぐ 光と水へ', 34, a=1.0)
        return
    cam = WIDE
    st = dict(light=0.0, dawn=0.2, cur=0.0, in_bed=True, eyes='open', phone_at='night', screen='alarm', ring=0.8, water=0.0)
    if t < t_night:
        # Before: hand reaches to the phone in bed, then rewind
        pr = P(t, t_reach, 1.2) * (1 - P(t, t_rew, 1.0))
        if pr > 0:
            st['hand'] = lerpp((SHOULDER[0] - 40, SHOULDER[1] + 10), (PHONE_NIGHT[0] + 22, PHONE_NIGHT[1] + 10), pr)
        if t >= t_rew:
            st['ring'] = 0; st['screen'] = 'off'
        bed(c, cam, st, t)
        if t < t_rew:
            dtag(c, 120, PY0 + 60, 'Before：布団の中でスマホへ手が伸びる', 34, a=P(t, t_room + 0.3, 0.5))
        else:
            dtag(c, 120, PY0 + 60, '◀◀ 巻き戻し', 34, a=P(t, t_rew, 0.3) * (1 - P(t, t_rew + 1.6, 0.3)), col=MUST)
            dtag(c, 120, PY0 + 60, '分かれ道', 34, a=P(t, t_rew + 1.9, 0.4))
            dtag(c, 120, PY0 + 140, '変える条件：スマホの置き場所／最初に触る小物', 34, a=P(t, t_cond, 0.5))
        return
    if t < t_morn:
        # the night before: phone moves to the shelf, mug gets water (wide, dark)
        st.update(dawn=0.0, ring=0, screen='off', eyes='open')
        pm = P(t, t_night + 0.6, 1.4)
        st['phone_at'] = lerpp(PHONE_NIGHT, PHONE_SHELF, pm) if pm < 1 else 'shelf'
        st['water'] = 0.7 * P(t, t_cupw + 0.3, 1.0)
        bed(c, cam, st, t)
        dtag(c, 120, PY0 + 60, '前の晩', 34, a=P(t, t_night, 0.4))
        if pm > 0:
            c.arrow(bezier(Cam(cam).m(PHONE_NIGHT[0], PHONE_NIGHT[1] - 60), (600, PY0 + 40), Cam(cam).m(PHONE_SHELF[0], PHONE_SHELF[1] - 60), 40),
                    MUST, 6, 24, prog=pm)
        dtag(c, 1800, PY0 + 140, 'マグカップに水', 30, 'rm', a=P(t, t_cupw, 0.4))
        return
    # the next morning
    st.update(dawn=0.85, phone_at='shelf', screen='alarm', ring=0.9, water=0.7)
    if t >= t_stop - 1.6:
        st.update(in_bed=False)
        x = lerp(STAND_BED, STAND_SHELF, P(t, t_stop - 1.6, 1.2))
        st['fig_x'] = x
        st['fig_walk'] = (x - STAND_BED) / 30 if x < STAND_SHELF - 1 else None
    if P(t, t_stop, 0) >= 1:
        st.update(ring=0, screen='off')
    if t >= t_walk:
        x = lerp(STAND_SHELF, STAND_WIN - 40, P(t, t_walk, 1.0))
        st['fig_x'] = x; st['fig_walk'] = (x - STAND_SHELF) / 30 if x < STAND_WIN - 41 else None
    po = P(t, t_cur, 0.9)
    st['cur'] = po
    st['light'] = 0.85 * po
    if t >= t_mug - 1.0:
        x = lerp(STAND_WIN - 40, STAND_TABLE, P(t, t_mug - 1.0, 1.0))
        st['fig_x'] = x; st['fig_walk'] = (x - STAND_WIN) / 30 if x < STAND_TABLE - 1 else None
    # close-ups with the hand
    lift = P(t, t_sip - 0.5, 0.5) * (1 - P(t, t_set - 0.4, 0.4))
    if lift > 0:
        st['mug_at'] = (MUG[0], MUG[1] - 70 * lift)
        st['water'] = 0.7 - 0.2 * P(t, t_sip, 0.8)
    if t_stop - 0.7 <= t < t_stop + 0.8:
        cam = cam_lerp(WIDE, CU_SHELF, P(t, t_stop - 0.7, 0.4))
        st['cu_hand'] = lerpp((PHONE_SHELF[0] + 60, PHONE_SHELF[1] + 40), (PHONE_SHELF[0] + 4, PHONE_SHELF[1] + 6), P(t, t_stop - 0.3, 0.3))
        st['fig_x'] = None
    elif t_cur - 0.6 <= t < t_cur + 1.6:
        cam = cam_lerp(WIDE, CU_WIN, P(t, t_cur - 0.6, 0.4))
        st['cu_hand'] = (lerp(CUR_X0, CUR_X1 - CUR_OPEN_W, po) + 8, 300)
        st['cu_from'] = (-120, 160)
        st['fig_x'] = None
    elif t_sip - 0.8 <= t < t_set + 0.6:
        cam = cam_lerp(WIDE, CU_MUG, P(t, t_sip - 0.8, 0.4))
        m = st.get('mug_at', MUG)
        st['cu_hand'] = (m[0] - 30, m[1] + 8)
        st['cu_from'] = (-150, 120)
        st['fig_x'] = None
    bed(c, cam, st, t)
    if cam == WIDE:
        dtag(c, 120, PY0 + 60, '翌朝', 34, a=P(t, t_morn, 0.4))
        steps = [('① 離れた目覚ましを止める', t_stop + 0.9), ('② カーテンを端まで引く', t_cur + 1.7), ('③ マグカップの水を一口', t_set + 0.7)]
        for i, (s, tt) in enumerate(steps):
            dtag(c, 120, PY0 + 150 + i * 80, s, 30, a=P(t, tt, 0.5), col=MUST if i == 0 else PAPER)


# ---------------- Part 7 ----------------
@part('ep05_p07.wav', '光・水分・二分以内の動きで脳を起こす', '水分を補ってから 小さな動きと温かい一杯へ繋ぐ')
def p07(c, t):
    clip = 'ep05_p07.wav'
    t1 = KW(clip, 'まずは窓辺') - 0.3
    t2 = KW(clip, 'マグカップ1杯') - 0.3
    t3 = KW(clip, '2分以内') - 0.3
    tcf = KW(clip, 'なお') - 0.2
    tw = KW(clip, 'まずは水で') - 0.2
    a = P(t, 0.2, 0.5)
    c.text(160, 205, '起きてから30分のタイムライン', 30, TEAL, 'lm', True, a=a)
    x0, x1, y = 200, 1720, 330
    dial_ticks(c, x0, x1, y, mix(PAPER, INK, a), n=30, major=5, h=10, hm=22, w=2)
    for m in (0, 10, 20, 30):
        c.text(lerp(x0, x1, m / 30), y + 34, f'{m}分', 24, INK, 'mm', False, a=a)
    marks = [(1.5, '① 窓辺の光', t1), (7, "② マグカップの水", t2), (14, "③ 2分以内の動き", t3)]
    for i, (m, s, tt) in enumerate(marks):
        ai = P(t, tt, 0.5)
        if ai <= 0:
            continue
        x = lerp(x0, x1, m / 30)
        c.circle(x, y, 13, fill=mix(PAPER, TEAL, ai))
        c.line([(x, y + 60), (x, y + 110)], mix(PAPER, TEAL, ai), 3)
        c.text(x, y + 140, s, 32, INK, 'mm', True, a=ai)
    # icons under the timeline (one mug only)
    a1 = P(t, t1, 0.5)
    if a1 > 0:
        ic_window(c, lerp(x0, x1, 1.5 / 30) + 60, 640, 0.75, 1.0, mix(PAPER, INK, a1))
    a2 = P(t, t2, 0.5)
    if a2 > 0:
        ic_mug(c, lerp(x0, x1, 7 / 30) + 60, 660, 0.9, 0.55, mix(PAPER, INK, a2), steam=P(t, tw + 2.0, 1.0), t=t)
        ps = P(t, tw + 2.0, 0.6)
        c.text(lerp(x0, x1, 7 / 30) + 60, 820, 'あとで温かい一杯', 28, TEAL, 'mm', True, a=ps)
    a3 = P(t, t3, 0.5)
    if a3 > 0:
        xx = lerp(x0, x1, 14 / 30)
        e1 = P(t, KW(clip, 'スクワット') - 0.3, 0.5)
        e2 = P(t, KW(clip, 'お湯を') - 0.3, 0.5)
        c.text(xx - 120, 590, '例：歯みがきの後に', 28, INK, 'lm', False, a=e1)
        c.text(xx - 120, 636, 'スクワット10回', 32, INK, 'lm', True, a=e1)
        c.text(xx - 120, 720, '例：湯を沸かす間に', 28, INK, 'lm', False, a=e2)
        c.text(xx - 120, 766, '背中を伸ばす', 32, INK, 'lm', True, a=e2)
    pc = P(t, tcf, 0.5)
    if pc > 0:
        c.rect(1250, 560, 1760, 840, fill=mix(PAPER, MUST, 0.14 * pc), outline=mix(PAPER, MUST, pc), w=3, r=14)
        c.text(1280, 600, '注釈：カフェイン', 28, INK, 'lm', True, a=pc)
        c.text(1280, 652, '眠気を促すアデノシンの', 28, INK, 'lm', False, a=pc)
        c.text(1280, 698, '受容体をブロックし、覚醒を助ける', 28, INK, 'lm', False, a=pc)
        c.text(1280, 770, 'Porkka-Heiskanen（2011）', 26, TEAL, 'lm', True, a=pc)


# ---------------- Part 8 ----------------
def ic_clothes(c, cx, cy, col):
    for i in range(3):
        y = cy - i * 26
        c.rect(cx - 90 + i * 6, y - 22, cx + 90 - i * 6, y + 2, fill=PAPER, outline=col, w=4, r=6)


@part('ep05_p08.wav', '前夜のひと手間で 朝の迷いを消す', '前夜に定位置を決めておけば 朝は迷わず動ける')
def p08(c, t):
    clip = 'ep05_p08.wav'
    tb = KW(clip, 'ビジネス') - 0.3
    ts = KW(clip, '学生向け') - 0.3
    tm = KW(clip, '前夜のうちにマグ') - 0.3
    if t < tb:
        a = P(t, 0.2, 0.5)
        c.text(960, 330, '実践 3 / 3', 30, MUST, 'mm', True, a=a)
        c.text(960, 420, '起き抜けの脳は 決断が苦手', 52, INK, 'mm', 'serif', a=a)
        pb = P(t, KW(clip, '着る服') - 0.3, 0.5)
        c.text(960, 560, '朝になってから「服」や「小物」を探す', 36, INK, 'mm', True, a=pb)
        c.text(960, 630, 'それだけで負担が増える', 34, TEAL, 'mm', True, a=P(t, KW(clip, '負担') - 0.3, 0.5))
        return
    if t < tm:
        # left: night (time-management texts) / right: morning (student guide)
        a = P(t, tb, 0.5)
        c.rect(160, 190, 930, 860, fill=mix(PAPER, INK, a), r=18)
        c.text(200, 240, '前の晩（時間管理のテキスト）', 30, PAPER, 'lm', True, a=a, bg=INK)
        c.text(200, 300, '翌朝の服・朝食の段取りを用意', 32, PAPER, 'lm', True, a=a, bg=INK)
        c.line([(240, 700), (850, 700)], mix(INK, PAPER, 0.6 * a), 6)
        ic_clothes(c, 420, 690, mix(INK, PAPER, 0.8 * a))
        c.text(545, 790, '朝の慌ただしさと不安を減らす', 28, PAPER, 'mm', False, a=a, bg=INK)
        b = P(t, ts, 0.5)
        if b > 0:
            box(c, 990, 190, 1760, 860, b)
            c.text(1030, 240, '翌朝（学生向けの実践ガイド）', 30, INK, 'lm', True, a=b)
            c.text(1030, 300, '歯みがき・洗顔をゆっくり', 32, INK, 'lm', True, a=b)
            p = pose_stand(1300, 760, 1.4)
            p['rh'] = (1330, 520)
            draw_fig(c, p, 1.4, mix(PAPER, INK, b), 6)
            c.line([(1322, 528), (1350, 476)], mix(PAPER, TEAL, b), 6)
            c.rect(1480, 610, 1680, 640, fill=mix(PAPER, INK, b), r=6)
            c.text(1580, 690, '洗面台', 26, INK, 'mm', False, a=b)
            c.text(1375, 820, '今、手に触れている感覚へ意識を向ける', 28, INK, 'mm', False, a=P(t, KW(clip, '感覚') - 0.3, 0.5))
        return
    # the bedroom, night: put the mug at the fixed place
    pm = P(t, tm + 0.4, 1.2)
    st = dict(light=0.0, dawn=0.0, cur=0.0, in_bed=False, fig_x=STAND_TABLE - 30, phone_at='shelf', screen='off',
              mug_at=lerpp((MUG[0] - 120, MUG[1] - 150), MUG, pm), water=0.0)
    if pm < 1:
        st['fig_hand'] = (st['mug_at'][0] - 18, st['mug_at'][1] + 6)
    bed(c, WIDE, st, t)
    dtag(c, 120, PY0 + 60, '前の晩：マグカップはテーブルの定位置へ', 32, a=P(t, tm, 0.5))


# ---------------- Part 9 ----------------
def ic_lamp(c, cx, cy, on, col):
    c.line([(cx, cy - 110), (cx, cy - 40)], col, 4)
    c.arc(cx, cy, 60, 180, 360, col, 6)
    c.line([(cx - 60, cy), (cx + 60, cy)], col, 6)
    if on > 0:
        for i in range(5):
            a = math.radians(20 + i * 35)
            c.line([(cx + math.cos(a) * 80, cy + math.sin(a) * 80), (cx + math.cos(a) * 130, cy + math.sin(a) * 130)], mix(PAPER, MUST, on), 7)


@part('ep05_p09.wav', 'スヌーズ連打と暗い朝への備え', '暗い朝は部屋の明かりを使い 最低ラインで繋ぐ')
def p09(c, t):
    clip = 'ep05_p09.wav'
    t1 = KW(clip, '一つ目のつまずき') - 0.3
    t2 = KW(clip, '二つ目のつまずき') - 0.3
    t3 = KW(clip, 'どうしても') - 0.3
    if t < t2:
        a = P(t, t1, 0.5)
        c.text(160, 205, 'つまずき① スヌーズを何度も押して二度寝', 34, INK, 'lm', True, a=a)
        # bed + clock that needs standing up
        bx = 260
        c.rect(bx, 560, bx + 560, 600, outline=mix(PAPER, INK, a), w=4, r=10)
        c.line([(bx + 20, 600), (bx + 20, 680)], mix(PAPER, INK, a), 6)
        c.line([(bx + 540, 600), (bx + 540, 680)], mix(PAPER, INK, a), 6)
        c.rect(bx, 470, bx + 30, 680, outline=mix(PAPER, INK, a), w=4, r=6)
        c.line([(120, 680), (1800, 680)], mix(PAPER, INK, 0.6 * a), 3)
        pm = P(t, KW(clip, 'だったら') - 0.3, 1.2)
        cxk = lerp(bx + 80, 1400, pm)
        cyk = lerp(530, 520, pm)
        c.circle(cxk, cyk, 46, fill=PAPER, outline=mix(PAPER, INK, a), w=6)
        c.line([(cxk, cyk), (cxk, cyk - 28)], mix(PAPER, INK, a), 5); c.line([(cxk, cyk), (cxk + 20, cyk + 6)], mix(PAPER, INK, a), 4)
        if pm <= 0:
            c.text(bx + 280, 760, '横になったまま指だけで止められる', 30, INK, 'mm', True, a=P(t, KW(clip, 'ベッドに横') - 0.3, 0.5))
        else:
            c.rect(1330, 566, 1470, 680, outline=mix(PAPER, INK, pm), w=4)
            c.arrow([(bx + 600, 440), (1300, 440)], mix(PAPER, TEAL, pm), 6, 24)
            c.text(1400, 760, '立ち上がらないと止められない位置へ', 30, TEAL, 'mm', True, a=pm)
        return
    if t < t3:
        a = P(t, t2, 0.5)
        c.text(160, 205, 'つまずき② 曇りの日・冬の暗い朝', 34, INK, 'lm', True, a=a)
        c.rect(260, 320, 640, 700, outline=mix(PAPER, INK, a), w=5)
        c.line([(450, 320), (450, 700)], mix(PAPER, INK, a), 3)
        for cx_, cy_ in ((360, 430), (540, 520)):
            c.ellipse(cx_ - 70, cy_ - 28, cx_ + 70, cy_ + 28, fill=mix(PAPER, INK, 0.25 * a))
        c.text(450, 760, '外の光が弱い', 32, INK, 'mm', True, a=a)
        pl = P(t, KW(clip, '天井の照明') - 0.3, 0.6)
        ps = P(t, KW(clip, '心理学の教科書') - 0.3, 0.5)
        c.text(1000, 330, '心理学の教科書：光が足りないときは', 28, INK, 'lm', False, a=ps)
        c.text(1000, 376, '室内の明るい照明で体内時計を補う', 28, INK, 'lm', False, a=ps)
        ic_lamp(c, 1300, 560, pl, mix(PAPER, INK, max(ps, pl)))
        c.text(1300, 790, '天井の照明をしっかり点ける', 32, TEAL, 'mm', True, a=pl)
        return
    a = P(t, t3, 0.5)
    c.text(160, 205, '起きられない日の最低ライン', 34, INK, 'lm', True, a=a)
    ic_window(c, 640, 520, 1.3, 0.10 * P(t, KW(clip, '10センチ') - 0.2, 0.8), mix(PAPER, INK, a))
    c.text(640, 780, 'カーテン 10cm', 40, INK, 'mm', True, a=P(t, KW(clip, '10センチ') - 0.2, 0.5))
    c.text(960, 520, '＋', 60, TEAL, 'mm', True, a=P(t, KW(clip, '水を一口') - 0.4, 0.5))
    ic_mug(c, 1280, 540, 1.3, 0.55, mix(PAPER, INK, P(t, KW(clip, '水を一口') - 0.4, 0.5)))
    c.text(1280, 780, '水を一口', 40, INK, 'mm', True, a=P(t, KW(clip, '水を一口') - 0.4, 0.5))


# ---------------- Part 10-1 ----------------
def ic_bedclock(c, cx, cy, col):
    c.rect(cx - 130, cy + 10, cx + 30, cy + 40, outline=col, w=5, r=8)
    c.rect(cx - 140, cy - 40, cx - 116, cy + 70, outline=col, w=5, r=6)
    c.circle(cx + 110, cy - 10, 34, outline=col, w=5)
    c.line([(cx + 110, cy - 10), (cx + 110, cy - 30)], col, 4)
    c.arrow([(cx + 40, cy - 60), (cx + 90, cy - 60)], col, 4, 14)


@part('ep05_p10_a.wav', '今夜整える三か所', 'ベッド周り・窓辺・テーブルの三か所を整える')
def p10a(c, t):
    clip = 'ep05_p10_a.wav'
    tt = [KW(clip, 'ベッドの周り'), KW(clip, '窓辺'), KW(clip, 'テーブルの上')]
    data = [('ベッド周り', lambda c, x, y, col: ic_bedclock(c, x, y, col), ['目覚ましは', '立ち上がって止める位置']),
            ('窓辺', lambda c, x, y, col: ic_window(c, x, y, 0.85, 0.0, col), ['カーテンの周りに', '障害物を置かない']),
            ('テーブル', lambda c, x, y, col: ic_mug(c, x, y, 1.0, 0.6, col), ['水用のマグカップを', '決まった場所に1つ'])]
    cur = -1
    for i, tv in enumerate(tt):
        if P(t, tv - 0.6, 0) >= 1:
            cur = i
    for i, (name, ic, lns) in enumerate(data):
        x0 = 160 + i * 550; x1 = x0 + 500
        on = P(t, tt[i] - 0.6, 0.4)
        act = (i == cur)
        a = 0.35 + 0.65 * on
        c.rect(x0, 180, x1, 870, fill=mix(PAPER, TEAL, 0.10) if act else None, outline=mix(PAPER, TEAL if act else INK, a), w=6 if act else 3, r=18)
        c.circle(x0 + 60, 240, 32, fill=mix(PAPER, TEAL, a))
        c.text(x0 + 60, 240, str(i + 1), 34, PAPER, 'mm', True, bg=TEAL, reg=False)
        c.text(x0 + 110, 240, name, 44, INK, 'lm', True, a=a)
        ic(c, x0 + 250, 460, mix(PAPER, INK, a))
        for j, l in enumerate(lns):
            c.text(x0 + 250, 680 + j * 56, l, 32, INK, 'mm', j == 0, a=a, maxw=450)
        if i < cur:
            c.line([(x1 - 80, 240), (x1 - 62, 260), (x1 - 30, 222)], TEAL, 8)


# ---------------- Part 10-2 ----------------
@part('ep05_p10_b.wav', '翌朝の窓辺とマグカップ', '明日の朝 布団を出て最初に触る小物は何にしますか')
def p10b(c, t):
    clip = 'ep05_p10_b.wav'
    t_out = KW(clip, 'ベッドを出て') - 0.3
    t_cur = KW(clip, 'カーテン') - 0.2
    t_mug = KW(clip, 'マグカップ') - 0.6
    t_sip = KW(clip, 'まずは水') - 0.2
    t_steam = KW(clip, '温かい') - 0.4
    t_q = KW(clip, '明日の朝') - 0.3
    if t >= t_q:
        a = P(t, t_q, 0.6)
        c.rect(0, PY0, 1920, PY1, fill=INK)
        c.text(960, 470, '明日の朝、布団から出て', 64, PAPER, 'mm', 'serif', a=a, bg=INK)
        c.text(960, 580, '最初に触る小物は、何にしますか。', 64, PAPER, 'mm', 'serif', a=P(t, t_q + 1.2, 0.6), bg=INK)
        return
    st = dict(light=0.0, dawn=0.85, cur=0.0, in_bed=True, eyes='closed', phone_at='shelf', screen='off', water=0.7)
    if t >= KW(clip, '翌朝') - 0.2:
        st['eyes'] = 'open'
    if t >= t_out:
        st['in_bed'] = False
        x = lerp(STAND_BED, STAND_WIN - 40, P(t, t_out, 1.4))
        st['fig_x'] = x; st['fig_walk'] = (x - STAND_BED) / 30 if x < STAND_WIN - 41 else None
    po = P(t, t_cur + 0.6, 1.0)
    st['cur'] = po; st['light'] = 0.85 * po
    if 0 < po < 1:
        st['fig_hand'] = (lerp(CUR_X0, CUR_X1 - CUR_OPEN_W, po) + 6, 300)
    if t >= t_mug:
        x = lerp(STAND_WIN - 40, STAND_TABLE, P(t, t_mug, 1.0))
        st['fig_x'] = x; st['fig_walk'] = (x - STAND_WIN) / 30 if x < STAND_TABLE - 1 else None
    lift = P(t, t_sip - 0.4, 0.5) * (1 - P(t, t_sip + 1.4, 0.5))
    if lift > 0:
        st['mug_at'] = (MUG[0], MUG[1] - 140 * lift)
        st['fig_hand'] = (MUG[0] - 22, MUG[1] - 140 * lift + 6)
    if t >= t_sip:
        st['water'] = 0.5
    st['steam'] = P(t, t_steam, 1.0)
    bed(c, WIDE, st, t)


# ---------------- Part 10-3 ----------------
@part('ep05_p10_c.wav', '第六講予告', '')
def p10c(c, t):
    clip = 'ep05_p10_c.wav'
    t_note = KW(clip, '閉じたまま') - 0.3
    c.rect(260, 175, 1660, 875, fill=TEAL, r=24)
    Lc = PAPER
    c.line([(420, 560), (1500, 560)], Lc, 6)
    # drained mug (no water, no steam)
    c.rect(560, 400, 740, 556, outline=Lc, w=8, r=16)
    c.arc(750, 470, 38, 270, 90, Lc, 8)
    # closed notebook next to it
    c.rect(880, 470, 1240, 556, fill=mix(TEAL, INK, 0.35), outline=Lc, w=6, r=8)
    c.line([(900, 470), (900, 556)], mix(TEAL, PAPER, 0.6), 4)
    c.rect(1180, 470, 1196, 560, fill=MUST)
    pf = P(t, t_note + 0.5, 1.2)
    if pf > 0:
        hx, hy = lerp(1460, 1232, pf), lerp(380, 476, pf)
        c.line([(hx + 140, hy - 90), (hx, hy)], PAPER, 14)
        c.circle(hx, hy, 12, fill=PAPER)
    c.text(960, 690, '次回 第6講', 40, MUST, 'mm', True, bg=TEAL)
    c.text(960, 775, '先延ばしを断ち、最初の五分に手をつける脳科学', 52, PAPER, 'mm', True, bg=TEAL, maxw=1300)
