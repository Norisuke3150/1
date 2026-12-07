# -*- coding: utf-8 -*-
import json, math, os
from lib import *
from bedroom import *

ASR = json.load(open(os.environ['EP04_ASR']))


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
    c.clipped(box, lambda s: room(s, cam, st, t))


def dtag(c, x, y, s, size=32, anchor='lm', a=1.0, col=PAPER, tc=INK):
    """filled tag for use on the dark panel"""
    if a <= 0:
        return
    w = c.textw(s, size) + 36
    x0 = x if anchor == 'lm' else (x - w / 2 if anchor == 'mm' else x - w)
    c.rect(x0, y - size * 0.85, x0 + w, y + size * 0.85, fill=mix(INK, col, a), r=10)
    c.text(x0 + w / 2, y, s, size, tc, 'mm', True, a=a, bg=col)


def box(c, x0, y0, x1, y1, a=1.0, col=INK, w=3, fill=None):
    if a <= 0:
        return
    c.rect(x0, y0, x1, y1, fill=mix(PAPER, fill, a) if fill else None, outline=mix(PAPER, col, a), w=w, r=16)


def flow(c, items, y, a_list, size=34, h=110, gap=70, x0=None, hl=None):
    """row of boxes with arrows; items list of (line1, line2)"""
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


CU_STAND = (PHONE_STAND[0], PHONE_STAND[1], 5.0)
MED = (700, 350, 2.0)
CU_HELD = (PHONE_HELD[0], PHONE_HELD[1] + 4, 4.4)


# ---------------- Part 1 ----------------
@part('ep04_p01.wav', '時間を見ただけなのに、なぜこうなった？', '時刻を見ただけのつもりが 気づけば深夜一時')
def p01(c, t):
    clip = 'ep04_p01.wav'
    t_out = KW(clip, 'そろそろ寝よう') - 0.3
    t_lift = KW(clip, '持ち上げ') - 1.0
    t_n = KW(clip, '通知')
    t_late = KW(clip, '時計が見えた')
    t_q = KW(clip, '時間を見ただけ')
    SFX.setdefault(clip, [(t_n, 'pop')])
    cam = cam_lerp(CU_STAND, MED, P(t, t_out, 3.0))
    cam = cam_lerp(cam, CU_HELD, P(t, t_n + 0.5, 0.9))
    pl = P(t, t_lift, 1.0)
    st = dict(cable_near=True, eyes='open')
    if pl <= 0:
        st.update(phone_at='stand', screen='hourglass', glow=0.55)
        if P(t, t_lift - 1.2, 0) >= 1:
            st['hand'] = lerpp((SHOULDER[0] - 40, SHOULDER[1] + 10), (PHONE_STAND[0] + 22, PHONE_STAND[1] + 10), P(t, t_lift - 1.2, 1.2))
    else:
        pos = lerpp(PHONE_STAND, PHONE_HELD, pl)
        st.update(phone_at=pos if pl < 1 else 'held', glow=0.85, cable_near=pl < 0.15)
        st['screen'] = 'time'
        st['hand'] = (pos[0] + 22, pos[1] + 30)
        if P(t, t_n, 0) >= 1:
            st['screen'] = 'notif'
        if P(t, t_n + 0.5, 0) >= 1:
            st['screen'] = 'feed'
            st['thumb'] = (L(t, t_n + 0.5, 1.1) * 3) % 1.0 if t < t_late else None
            st['hand'] = None
        if P(t, t_late, 0) >= 1:
            st['screen'] = 'late'; st['thumb'] = None
    tt = L(t, t_lift, 30) * 30 if t > t_n + 0.5 else 0
    bed(c, cam, st, t + tt)
    return dict(ha=P(t, t_q, 0.5), sa=P(t, KW(clip, 'ところが'), 0.5))


# ---------------- Part 2 ----------------
@part('ep04_p02.wav', '今夜変えるのは「充電器」と「置き時計」', '充電場所を離し 時刻確認をスマホから切り離す')
def p02(c, t):
    clip = 'ep04_p02.wav'
    t1 = KW(clip, '枕元の充電器')
    t2 = KW(clip, '翌番')
    p1 = P(t, t1, 1.6)
    moved = P(t, t1 + 1.6, 0) >= 1
    st = dict(eyes='open', phone_at='far' if moved else 'stand', screen='off', glow=0.0,
              cable_near=not moved, cable_far=moved, clock=P(t, t2, 0) >= 1)
    bed(c, WIDE, st, t)
    k = Cam(WIDE)
    if p1 > 0:
        a, b = k.m(OUT_NEAR[0] + 40, OUT_NEAR[1] - 60), k.m(OUT_FAR[0] - 20, OUT_FAR[1] - 60)
        pts = bezier(a, ((a[0] + b[0]) / 2, PY0 + 60), b, 40)
        c.arrow(pts, TEAL, 8, 28, prog=p1, outline=PAPER)
        dtag(c, 120, PY0 + 60, '① 充電器を手の届かない場所へ', 36, a=P(t, t1 - 0.2, 0.5))
    pc = P(t, t2, 0.6)
    if pc > 0:
        x, y = k.m(*CLOCK_ST)
        c.circle(x, y, 46, outline=mix(INK, MUST, pc), w=5)
        dtag(c, 120, PY1 - 60, '② 翌晩、時刻確認は置き時計で', 36, a=pc, col=MUST)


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
    c.text(220, 420, num, 150, TEAL, 'lm', True, a=a)
    nx = 220 + c.textw(num, 150) + 20
    c.text(nx, 380, num_unit[0], 40, INK, 'lm', True, a=a)
    c.text(nx, 440, num_unit[1], 32, INK, 'lm', False, a=a)
    c.rect(220, 540, 1700, 543, fill=mix(PAPER, INK, 0.2 * a))
    c.text(220, 600, '対象', 30, PAPER, 'lm', True, a=a, bg=INK, reg=False)
    c.rect(212, 578, 292, 622, fill=mix(PAPER, INK, a), r=8)
    c.text(252, 600, '対象', 28, PAPER, 'mm', True, a=a, bg=INK)
    c.text(316, 600, who, 34, INK, 'lm', True, a=a)
    c.rect(212, 650, 352, 694, fill=mix(PAPER, INK, a), r=8)
    c.text(282, 672, '測った内容', 26, PAPER, 'mm', True, a=a, bg=INK)
    c.text(376, 672, what, 32, INK, 'lm', False, a=a, maxw=1340)
    vis(c, a)


@part('ep04_p03.wav', '夜の画面と睡眠をめぐる調査データ', '成人の約四割が睡眠に悩み 画面時間も長時間化')
def p03(c, t):
    clip = 'ep04_p03.wav'
    t1, t2, t3 = KW(clip, 'クリーブランド') - 0.5, KW(clip, 'ニール') - 0.6, KW(clip, '大学生を対象') - 0.4
    t4 = KW(clip, 'では、なぜ') - 0.2
    if t < t1:
        a = P(t, 0.2, 0.5)
        c.text(960, 470, '米国の大学向け学習ガイド・メディア調査の整理から', 44, INK, 'mm', True, a=a)
        c.text(960, 560, '1つの調査ごとに見ていきます', 34, INK, 'mm', False, a=a)
        return
    if t < t2:
        def v(c, a):
            for i in range(10):
                person(c, 1000 + i * 70, 760, 0.9, mix(PAPER, TEAL if i < 4 else mix(PAPER, INK, 0.35), a))
            c.text(1340, 830, '10人中およそ4人のイメージ', 24, INK, 'mm', False, a=a)
        survey(c, P(t, t1, 0.5), 1, 'クリーブランドクリニックが紹介した調査', '成人', '十分な睡眠をとるのに苦労していると報告',
               'ほぼ40%', ('の成人', '睡眠に苦労'), v)
        return
    if t < t3:
        def v(c, a):
            x0, x1, y = 1000, 1700, 760
            c.rect(x0, y - 26, x1, y + 26, outline=mix(PAPER, INK, a), w=3, r=6)
            c.rect(x0, y - 26, x0 + (x1 - x0) * 8.8 / 24 * P(t, t2 + 1.0, 1.0), y + 26, fill=TEAL, r=6)
            for h in (0, 6, 12, 18, 24):
                c.text(x0 + (x1 - x0) * h / 24, y + 52, f'{h}時間', 22, INK, 'mm', False, a=a)
            c.text(1350, 700, '1日24時間のうち', 24, INK, 'mm', False, a=a)
        survey(c, P(t, t2, 0.5), 2, 'ニールセン等の調査をまとめた報告', '成人', '1日あたりの平均の画面時間',
               '約8.8', ('時間', '1日平均'), v)
        return
    if t < t4:
        def v(c, a):
            for i in range(3):
                person(c, 1180 + i * 130, 780, 1.4, mix(PAPER, TEAL if i < 2 else mix(PAPER, INK, 0.35), a))
            pj = P(t, KW(clip, '日本でも') - 0.2, 0.5)
            c.text(960, 892 - 64, '', 10, INK, reg=False)
        survey(c, P(t, t3, 0.5), 3, '米国の大学生アンケート', '学部生', '学業よりソーシャルメディアに引き寄せられると回答',
               '3人に2人', ('（約67%）', '学部生'), v)
        pj = P(t, KW(clip, '日本でも') - 0.2, 0.5)
        if pj > 0:
            c.rect(220, 740, 940, 820, fill=mix(PAPER, MUST, 0.2 * pj), outline=mix(PAPER, MUST, pj), w=3, r=10)
            c.text(580, 780, '日本でも「睡眠キャンセル界隈」という言葉が', 24, INK, 'mm', False, a=pj)
        return
    a = P(t, t4, 0.6)
    c.text(960, 430, 'ここまでが調査の行動傾向', 52, INK, 'mm', True, a=a)
    c.arrow([(960, 500), (960, 590)], mix(PAPER, TEAL, a), 6, 24)
    c.text(960, 660, 'ここから脳と睡眠の仕組みへ', 52, TEAL, 'mm', True, a=a)


# ---------------- Part 4 ----------------
@part('ep04_p04.wav', '画面の光が「眠りの時計」を昼間に戻す', '暗い寝室の画面光が メラトニンの分泌を抑える')
def p04(c, t):
    clip = 'ep04_p04.wav'
    tb = KW(clip, '2010年') - 0.3
    tr = KW(clip, '暗い寝室で画面') - 0.2
    if t >= tr:
        st = dict(phone_at='held', screen='feed', glow=0.9, eyes='open', cable_near=False)
        bed(c, MED, st, t)
        return
    if t < tb:
        tag(c, 160, 205, '模式図', MUST, 30)
        ts = [KW(clip, '画面の光'), KW(clip, '思考差上角'), KW(clip, '消化体'), KW(clip, 'メラトニン')]
        items = [('目', '光を受け取る'), ('視交叉上核', '体内時計'), ('松果体', '小さな器官'), ('メラトニン', '分泌して眠りへ')]
        flow(c, items, 470, [P(t, x - 0.3, 0.5) for x in ts], size=44, h=150, gap=80)
        pa = P(t, KW(clip, '24時間') - 0.2, 0.5)
        c.text(960, 650, '約24時間周期の概日リズムを刻む', 34, INK, 'mm', True, a=pa)
        pd = P(t, KW(clip, '暗くなると') - 0.2, 0.5)
        c.text(960, 740, '暗くなると分泌が増え、眠りへ向かう', 34, TEAL, 'mm', True, a=pd)
        return
    a = P(t, tb, 0.5)
    tag(c, 160, 205, '研究データ', TEAL, 30, a=a)
    c.text(160, 262, '内分泌学の専門誌 J Clin Endocrinol Metab（2010年）', 32, TEAL, 'lm', True, a=a)
    c.text(160, 312, '対象：健康な成人（実験室研究）／ 通常の睡眠時間帯に浴びた光とメラトニン分泌', 26, INK, 'lm', False, a=a, maxw=1600)
    ox, oy, unit = 420, 800, 3.6
    c.line([(ox, oy), (1180, oy)], mix(PAPER, INK, a), 4)
    pb1 = P(t, KW(clip, '通常の睡眠') - 0.2, 0.6)
    pb2 = P(t, KW(clip, '50') - 0.4, 0.8)
    if pb1 > 0:
        c.rect(520, oy - 100 * unit * pb1, 720, oy, fill=mix(PAPER, TEAL, 0.35), outline=TEAL, w=4)
        c.text(620, oy + 36, '暗い環境', 32, INK, 'mm', True, a=pb1)
        c.text(620, oy - 100 * unit - 34, '基準', 30, INK, 'mm', True, a=pb1)
    if pb2 > 0:
        c.rect(880, oy - 50 * unit * pb2, 1080, oy, fill=MUST)
        c.dashed([(880, oy - 50 * unit), (1080, oy - 50 * unit)], INK, 3)
        c.text(980, oy + 36, '室内の明るい光', 32, INK, 'mm', True, a=pb2)
    pr = P(t, KW(clip, '50') + 0.4, 0.5)
    if pr > 0:
        c.text(1230, 470, 'メラトニン分泌が', 36, INK, 'lm', True, a=pr)
        c.text(1230, 560, '50%以上', 96, MUST, 'lm', True, a=pr)
        c.text(1230, 640, '抑えられた', 36, INK, 'lm', True, a=pr)
        c.text(1230, 700, '※棒は「50%以上」を示す目安の高さ', 22, INK, 'lm', False, a=pr)
    pn = P(t, KW(clip, '専門家の解説') - 0.2, 0.5)
    if pn > 0:
        c.rect(160, 836, 1760, 892, fill=mix(PAPER, MUST, 0.18 * pn), r=10)
        c.text(960, 864, '※目覚まし時計の液晶のような小さな光でも、体内時計やメラトニンの働きが乱れ得る（専門家の解説）', 24, INK, 'mm', False, a=pn, maxw=1560)


# ---------------- Part 5 ----------------
@part('ep04_p05.wav', '予測できない当たりが脳を覚醒させる', '光と予測不能な報酬の二重構造が 脳を止めない')
def p05(c, t):
    clip = 'ep04_p05.wav'
    t1 = KW(clip, 'いつ当たり') - 0.3
    t2 = KW(clip, '刺激的な映像') - 0.3
    t3 = KW(clip, '睡眠不足') - 0.3
    tr = KW(clip, '時間を見ただけ') - 0.2
    if t < t1 or t >= tr:
        late = t >= tr
        st = dict(phone_at='held', screen='late' if late else 'feed', glow=0.9, eyes='open')
        bed(c, CU_HELD if late else MED, st, t)
        return
    tag(c, 160, 205, '模式図', MUST, 30)
    if t < t2:
        n, a0 = 1, P(t, t1, 0.5)
        items = [('不規則な通知・投稿', '変動間隔スケジュール'), ('中脳辺縁系', '報酬システム'), ('ドーパミン', '放出')]
        al = [a0, P(t, KW(clip, '中の辺縁系') - 0.3, 0.5), P(t, KW(clip, 'ドーパミン') - 0.3, 0.5)]
        src = ('（SHRO, 2026 の解説）', P(t, KW(clip, 'スバロ') - 0.2, 0.5))
    elif t < t3:
        n = 2
        items = [('刺激的な映像', '「あと一本だけ」'), ('コルチゾール', 'ストレスに関わるホルモン'), ('脳が冴える', '')]
        al = [P(t, t2, 0.5), P(t, KW(clip, 'コルジゾール') - 0.3, 0.5), P(t, KW(clip, '冴えて') - 0.3, 0.5)]
        src = ('', 0)
    else:
        n = 3
        items = [('睡眠不足', ''), ('報酬ネットワーク', '反応性が高まる'), ('強い刺激へ', '判断が偏る')]
        al = [P(t, t3, 0.5), P(t, KW(clip, '報酬ネットワーク') - 0.3, 0.5), P(t, KW(clip, '目の前の') - 0.3, 0.5)]
        src = ('（研究報告より）', P(t, KW(clip, '研究で報告') - 0.2, 0.5))
    c.text(1760, 205, f'{n} / 3', 30, INK, 'rm', True)
    flow(c, items, 500, al, size=46, h=170, gap=80)
    if src[1] > 0:
        c.text(960, 690, src[0], 30, TEAL, 'mm', True, a=src[1])


# ---------------- Part 6 ----------------
CU_NEAR = (330, 560, 3.4)
CU_FAR = (1660, 545, 3.0)


@part('ep04_p06.wav', '枕元から「充電器」を切り離す', '変える条件はひとつ 充電器のコンセントを遠くへ移す')
def p06(c, t):
    clip = 'ep04_p06.wav'
    t_reach = KW(clip, '最初の一つ')
    t_rew = KW(clip, '巻き戻') - 0.2
    t_cond = KW(clip, '帰る条件')
    t_un = KW(clip, 'すっと抜き')
    t_in = KW(clip, '差し替え')
    t_pl = KW(clip, '底こへ') + 0.4
    t_off = KW(clip, '画面の光が消え') - 0.2
    t_card = KW(clip, 'ウエンディ') - 0.2
    t_back = KW(clip, '枕元から道具') - 0.2
    SFX.setdefault(clip, [(t_un, 'click'), (t_in, 'click'), (t_pl + 0.5, 'thud')])
    if t_card <= t < t_back:
        a = P(t, t_card, 0.5)
        c.text(160, 205, '研究データ', 30, TEAL, 'lm', True, a=a)
        c.text(160, 262, 'ウェンディ・ウッド教授らの研究', 36, TEAL, 'lm', True, a=a)
        box(c, 160, 300, 1760, 860, a)
        c.text(220, 470, '約43%', 170, TEAL, 'lm', True, a=a)
        c.text(820, 420, 'ほぼ毎日・同じ場所で', 40, INK, 'lm', True, a=a)
        c.text(820, 490, '行われていた割合（平均）', 40, INK, 'lm', True, a=a)
        c.rect(212, 640, 292, 684, fill=mix(PAPER, INK, a), r=8)
        c.text(252, 662, '対象', 28, PAPER, 'mm', True, a=a, bg=INK)
        c.text(316, 662, '行動日記で報告された日常の行動', 34, INK, 'lm', True, a=a)
        c.text(220, 760, '場所が同じだと、行動は考える前に始まりやすい', 30, INK, 'lm', False, a=a)
        return
    if t >= t_back:
        bed(c, WIDE, dict(phone_at='far', screen='off', cable_far=True, eyes='closed'), t)
        return
    # camera
    cam = WIDE
    if t >= t_un - 1.4:
        cam = cam_lerp(WIDE, CU_NEAR, P(t, t_un - 1.4, 0.9))
    if t >= t_un + 0.9:
        cam = cam_lerp(CU_NEAR, CU_FAR, P(t, t_un + 0.9, 1.1))
    if t >= t_pl + 0.9:
        cam = cam_lerp(CU_FAR, WIDE, P(t, t_pl + 0.9, 1.0))
    st = dict(eyes='open', phone_at='stand', screen='notif', glow=0.6, cable_near=True)
    # before: hand reaches, then rewinds
    pr = P(t, t_reach, 1.2) * (1 - P(t, t_rew, 1.0))
    if pr > 0:
        st['hand'] = lerpp((SHOULDER[0] - 40, SHOULDER[1] + 10), (PHONE_STAND[0] + 22, PHONE_STAND[1] + 10), pr)
    if P(t, t_un - 1.4, 0) >= 1:
        st['screen'] = 'off'; st['glow'] = 0.25
    pu = P(t, t_un, 0.3)
    if pu > 0:
        st['plug_near'] = 70 * pu
        st['hand_far'] = (OUT_NEAR[0] + 50 + 70 * pu, OUT_NEAR[1] + 10)
    if P(t, t_un + 0.8, 0) >= 1:
        st.update(cable_near=False, phone_at=None, glow=0, hand_far=None)
        st['cable_far'] = True
        pi = P(t, t_in, 0.3)
        st['plug_far'] = 70 * (1 - pi)
        if t < t_in + 0.6:
            st['hand_far'] = (OUT_FAR[0] + 50 + 70 * (1 - pi), OUT_FAR[1] + 10)
        pp = P(t, t_pl, 0.5)
        if pp > 0:
            pos = lerpp((PHONE_FAR[0] + 160, PHONE_FAR[1] - 60), PHONE_FAR, pp)
            st['phone_at'] = pos if pp < 1 else 'far'
            st['screen'] = 'time' if P(t, t_off, 0) < 1 else 'off'
            st['far_glow'] = 0.5 * (1 - P(t, t_off, 0.4))
            st['glow'] = st['far_glow']
            if pp < 1:
                st['hand_far'] = (pos[0] + 20, pos[1] + 20)
    bed(c, cam, st, t)
    # overlays (only in wide shots, never during the hand motion)
    if t_rew <= t < t_un - 1.4:
        dtag(c, 120, PY0 + 60, '◀◀ 巻き戻し', 34, a=P(t, t_rew, 0.3) * (1 - P(t, t_rew + 1.6, 0.3)), col=MUST)
        dtag(c, 120, PY0 + 60, '分かれ道', 34, a=P(t, t_rew + 1.9, 0.4))
        dtag(c, 120, PY0 + 140, '変える条件：充電器の置き場所 1つだけ', 34, a=P(t, t_cond, 0.5))
    if t < t_rew and P(t, t_reach - 0.5, 0) >= 1:
        dtag(c, 120, PY0 + 60, 'Before：枕元のスマホへ手が伸びる', 34, a=P(t, t_reach - 0.5, 0.5))
    pa = P(t, t_off + 0.8, 0.5)
    if pa > 0:
        dtag(c, 120, PY0 + 60, 'After：ベッドの周りに画面の光がない', 34, a=pa)


# ---------------- Part 7 ----------------
@part('ep04_p07.wav', '小さな置き時計と「画面の無力化」', '置き時計で代用し 白黒設定と通知オフで刺激を消す')
def p07(c, t):
    clip = 'ep04_p07.wav'
    tc = KW(clip, '光が控えめ') - 0.3
    tn = KW(clip, '通知をオフ') - 0.2
    tm = KW(clip, 'お休みモード') - 0.2
    tg = KW(clip, 'グレースケール') - 0.2
    cam = (455 + 440 / 2.4, 470, 2.4)
    st = dict(eyes='open', phone_at=None, clock=P(t, tc, 0) >= 1)
    bed(c, cam, st, t, box=(0, PY0, 1000, PY1))
    dtag(c, 120, PY0 + 50, '光が控えめな小さな置き時計（1つだけ）', 30, a=P(t, tc + 0.3, 0.5))
    # right: phone settings
    px0, py0, px1, py1 = 1060, 200, 1360, 820
    c.rect(px0, py0, px1, py1, outline=INK, w=6, r=36)
    c.rect(px0 + 18, py0 + 50, px1 - 18, py1 - 50, outline=mix(PAPER, INK, 0.3), w=2, r=12)
    gray = P(t, tg + 0.6, 0.8)
    cols = [MUST, TEAL, MUST, MUST, TEAL, MUST, TEAL, MUST, MUST, TEAL, MUST, TEAL]
    for i in range(12):
        x = px0 + 52 + (i % 3) * 82; y = py0 + 100 + (i // 3) * 92
        c.rect(x, y, x + 56, y + 56, fill=mix(cols[i], mix(PAPER, INK, 0.55 + 0.1 * (i % 2)), gray), r=14)
    c.text((px0 + px1) / 2, py1 - 120, '白黒（グレースケール）' if gray > 0.5 else 'カラー表示', 22, INK, 'mm', True)
    steps = [('通知オフ', tn), ('おやすみモード 自動ON', tm), ('画面を白黒に', tg)]
    for i, (s, tt) in enumerate(steps):
        y = 320 + i * 170
        a = P(t, tt, 0.5)
        if a <= 0:
            continue
        c.text(1420, y - 40, f'ステップ{1 if i < 2 else 2}', 24, TEAL, 'lm', True, a=a)
        c.text(1420, y + 10, s, 33, INK, 'lm', True, a=a, maxw=380)
        on = P(t, tt + 0.6, 0.3)
        sx = 1420
        c.rect(sx, y + 46, sx + 90, y + 90, fill=mix(mix(PAPER, INK, 0.25), TEAL, on), r=22)
        c.circle(lerp(sx + 22, sx + 68, on), y + 68, 17, fill=PAPER)


# ---------------- Part 8 ----------------
@part('ep04_p08.wav', '消灯三十分前からの「着陸ルート」', '消灯三十分前の合図で 刺激の少ない行動へ切り替える')
def p08(c, t):
    clip = 'ep04_p08.wav'
    pt = P(t, KW(clip, '1時間ほど前') - 0.3, 0.5)
    c.text(160, 205, '目安：寝る1時間ほど前から強い光・刺激的な活動を避ける（心理学の教科書より）', 26, INK, 'lm', False, a=pt, maxw=1600)
    pf = P(t, KW(clip, 'まずは消灯') - 0.3, 0.5)
    c.text(160, 255, 'まずは「消灯30分前」から', 32, TEAL, 'lm', True, a=pf)
    y = 520
    xs = [260, 720, 1180, 1640]
    labels = [('消灯30分前', '合図'), ('照明を', '少し落とす'), ('スマホを', '遠くへ挿す'), ('紙の本1ページ', 'または4-6-8呼吸')]
    ts = [KW(clip, 'まずは消灯'), KW(clip, '明かりを少し'), KW(clip, '遠くの充電器'), KW(clip, '紙の本')]
    al = [P(t, x - 0.3, 0.5) for x in ts]
    if al[0] > 0:
        c.line([(xs[0], y), (lerp(xs[0], xs[-1], max(0, (sum(1 for a in al if a > 0) - 1) / 3)), y)], mix(PAPER, INK, al[0]), 5)
    for i, (x, (l1, l2)) in enumerate(zip(xs, labels)):
        a = al[i]
        if a <= 0:
            continue
        last = (i == len(xs) - 1)
        c.circle(x, y, 30, fill=mix(PAPER, TEAL if last else INK, a))
        c.text(x, y, str(i + 1), 30, PAPER, 'mm', True, a=a, bg=TEAL if last else INK)
        c.text(x, y - 92, l1, 34, INK, 'mm', True, a=a)
        c.text(x, y - 50, l2, 30, INK, 'mm', False, a=a)
    pb = P(t, KW(clip, '4秒') - 0.3, 0.5)
    if pb > 0:
        box(c, 1290, 600, 1760, 720, pb, TEAL)
        c.text(1525, 640, '4-6-8呼吸', 30, TEAL, 'mm', True, a=pb)
        c.text(1525, 686, '4秒吸う・6秒止める・8秒吐く', 26, INK, 'mm', False, a=pb)
    pc = P(t, KW(clip, '涼しめ') - 0.3, 0.5)
    if pc > 0:
        c.rect(160, 780, 900, 860, fill=mix(PAPER, MUST, 0.18 * pc), outline=mix(PAPER, MUST, pc), w=3, r=12)
        c.text(530, 820, '注釈：寝室は少し涼しめが目安', 30, INK, 'mm', True, a=pc)


# ---------------- Part 9 ----------------
@part('ep04_p09.wav', '目覚まし兼用と「眠れない不安」の対策', 'ベッドで画面を見ない 最低ラインはコードを隅へ移す')
def p09(c, t):
    clip = 'ep04_p09.wav'
    t2 = KW(clip, '二つ目は') - 0.3
    tmin = KW(clip, '最低ライン') - 0.3
    tdoc = KW(clip, '眠れない状態') - 0.3
    if t < t2:
        a = P(t, 0.2, 0.5)
        c.text(160, 205, 'つまずき① 目覚ましとして枕元に置いてしまう', 34, INK, 'lm', True, a=a)
        # phone alarm
        c.rect(420, 330, 600, 640, outline=mix(PAPER, INK, a), w=6, r=28)
        c.text(510, 450, 'ALARM', 30, MUST, 'mm', True, a=a)
        c.text(510, 520, '6:30', 44, INK, 'mm', True, a=a)
        c.text(510, 700, 'スマホの目覚まし', 30, INK, 'mm', True, a=a)
        pb = P(t, KW(clip, '安価な') - 0.3, 0.5)
        if pb > 0:
            c.arrow([(700, 480), (1080, 480)], mix(PAPER, TEAL, pb), 8, 30)
            cx, cy = 1360, 480
            c.circle(cx, cy, 120, fill=PAPER, outline=mix(PAPER, INK, pb), w=8)
            for s_ in (-1, 1):
                c.circle(cx + s_ * 80, cy - 110, 34, fill=mix(PAPER, INK, pb))
                c.line([(cx + s_ * 70, cy + 105), (cx + s_ * 95, cy + 150)], mix(PAPER, INK, pb), 8)
            c.line([(cx, cy), (cx - 40, cy - 55)], mix(PAPER, INK, pb), 8)
            c.line([(cx, cy), (cx + 60, cy + 10)], mix(PAPER, INK, pb), 6)
            c.text(cx, 700, '専用の目覚まし置き時計', 32, TEAL, 'mm', True, a=pb)
            c.text(cx, 750, '安価なものでOK', 28, INK, 'mm', False, a=pb)
        return
    a = P(t, t2, 0.5)
    c.text(160, 205, 'つまずき② 眠れない不安で、ベッドで何度もスマホを見る', 34, INK, 'lm', True, a=a)
    cx, cy, rx, ry = 960, 400, 520, 125
    nodes = [('眠れない不安', -90), ('ベッドでスマホ', 0), ('ベッド＝起きて画面を見る場所', 90), ('さらに眠れない', 180)]
    tt = [KW(clip, '眠れない不安'), KW(clip, 'ベッドでスマートフォン'), KW(clip, '起きて画面'), KW(clip, '起きて画面') + 1.5]
    small = P(t, tmin, 0.6)
    for i in range(4):
        a0 = math.radians(nodes[i][1] + 25); a1 = math.radians(nodes[(i + 1) % 4][1] - 25)
        if a1 < a0:
            a1 += 2 * math.pi
        arc = [(cx + math.cos(lerp(a0, a1, u / 20)) * rx, cy + math.sin(lerp(a0, a1, u / 20)) * ry) for u in range(21)]
        c.arrow(arc, mix(PAPER, INK, a), 4, 18, prog=P(t, tt[(i + 1) % 4] - 0.4, 0.5) if i < 3 else P(t, tt[3] + 0.6, 0.5))
    for i, (s, ang) in enumerate(nodes):
        v = P(t, tt[i] - 0.3, 0.4)
        if v <= 0:
            continue
        nx, ny = cx + math.cos(math.radians(ang)) * rx, cy + math.sin(math.radians(ang)) * ry
        w = c.textw(s, 30) + 44
        hl = (i == 2)
        c.rect(nx - w / 2, ny - 32, nx + w / 2, ny + 32, fill=mix(PAPER, MUST, v * 0.3) if hl else PAPER, outline=mix(PAPER, MUST if hl else INK, v), w=4, r=30)
        c.text(nx, ny, s, 30, INK, 'mm', True, a=v)
    pm = P(t, tmin, 0.5)
    if pm > 0:
        c.rect(160, 600, 1060, 880, outline=mix(PAPER, TEAL, pm), w=5, r=16)
        c.text(200, 645, '最低ライン（どうしても別室に置けない夜）', 28, TEAL, 'lm', True, a=pm)
        for i, s in enumerate(['充電コードをベッドから届かない部屋の隅へ', '画面を下向きに伏せる', '通知を切る']):
            pi = P(t, KW(clip, ['充電コド', '下向き', '通知を切る'][i]) - 0.3, 0.4)
            c.text(200, 710 + i * 56, '✓ ' + s, 30, INK, 'lm', True, a=pi, maxw=840)
    pd = P(t, tdoc, 0.5)
    if pd > 0:
        c.rect(1100, 600, 1760, 880, fill=mix(PAPER, MUST, 0.15 * pd), outline=mix(PAPER, MUST, pd), w=5, r=16)
        c.text(1140, 650, '注意', 30, INK, 'lm', True, a=pd)
        c.text(1430, 730, '眠れない状態が', 32, INK, 'mm', True, a=pd)
        c.text(1430, 780, '週3晩以上・1か月以上続く場合は', 30, INK, 'mm', True, a=pd)
        c.text(1430, 830, '医療機関へ相談を', 32, INK, 'mm', True, a=pd)


# ---------------- Part 10-1 ----------------
def ic_clock(c, cx, cy, col):
    c.circle(cx, cy, 70, outline=col, w=7)
    c.line([(cx, cy), (cx, cy - 46)], col, 7); c.line([(cx, cy), (cx + 34, cy + 10)], col, 6)
    c.line([(cx - 40, cy + 62), (cx - 56, cy + 88)], col, 7); c.line([(cx + 40, cy + 62), (cx + 56, cy + 88)], col, 7)


def ic_outlet(c, cx, cy, col):
    c.rect(cx - 50, cy - 75, cx + 50, cy + 75, outline=col, w=6, r=12)
    for dy in (-28, 28):
        c.rect(cx - 9, cy + dy - 14, cx + 9, cy + dy + 14, fill=col)
    c.rect(cx + 70, cy + 10, cx + 120, cy + 50, fill=col, r=6)
    c.line([(cx + 120, cy + 30), (cx + 160, cy + 80)], col, 5)


def ic_moon(c, cx, cy, col):
    crescent(c, cx - 40, cy, 60, col, dx=0.45, dy=-0.25)
    c.rect(cx + 40, cy - 22, cx + 140, cy + 22, fill=mix(PAPER, TEAL, 1.0) if col != mix(PAPER, INK, 0.35) else col, r=22)
    c.circle(cx + 118, cy, 16, fill=PAPER)


@part('ep04_p10_a.wav', '今夜確認する三か所', '枕元・充電場所・通知設定の三か所を整える')
def p10a(c, t):
    clip = 'ep04_p10_a.wav'
    tt = [KW(clip, '枕元です'), KW(clip, '充電場所です'), KW(clip, '通知設定です')]
    data = [('枕元', ic_clock, ['置き時計が1つだけ', 'スマホとコードはない']),
            ('充電場所', ic_outlet, ['部屋の反対側・隣室の', 'コンセントに挿してある']),
            ('通知設定', ic_moon, ['おやすみモードが', '自動で入る'])]
    cur = -1
    for i, tv in enumerate(tt):
        if P(t, tv - 0.6, 0) >= 1:
            cur = i
    for i, (name, ic, lines) in enumerate(data):
        x0 = 160 + i * 550; x1 = x0 + 500
        on = P(t, tt[i] - 0.6, 0.4)
        act = (i == cur)
        a = 0.35 + 0.65 * on
        c.rect(x0, 180, x1, 870, fill=mix(PAPER, TEAL, 0.10) if act else None, outline=mix(PAPER, TEAL if act else INK, a), w=6 if act else 3, r=18)
        c.circle(x0 + 60, 240, 32, fill=mix(PAPER, TEAL, a))
        c.text(x0 + 60, 240, str(i + 1), 34, PAPER, 'mm', True, bg=TEAL, reg=False)
        c.text(x0 + 110, 240, name, 44, INK, 'lm', True, a=a)
        ic(c, x0 + 230, 450, mix(PAPER, INK, a))
        for j, l in enumerate(lines):
            c.text(x0 + 250, 650 + j * 56, l, 32, INK, 'mm', j == 0, a=a, maxw=450)
        if P(t, tt[i] + 2.5, 0) >= 1 and i < cur:
            c.line([(x1 - 80, 240), (x1 - 62, 260), (x1 - 30, 222)], TEAL, 8)


# ---------------- Part 10-2 ----------------
CU_CLOCK = (470, 400, 4.2)


@part('ep04_p10_b.wav', '翌晩の寝室', '今夜寝る前に 充電器をどのコンセントへ移しますか')
def p10b(c, t):
    clip = 'ep04_p10_b.wav'
    t_reach = KW(clip, '手が伸びた') - 0.4
    t_look = t_reach + 1.2 + 0.6
    t_close = KW(clip, '目を閉じる') - 0.6
    t_q = KW(clip, '今夜、あなた') - 0.3
    SFX.setdefault(clip, [(t_look, 'tick')])
    if t >= t_q:
        a = P(t, t_q, 0.6)
        c.rect(0, PY0, 1920, PY1, fill=INK)
        c.text(960, 440, '今夜、あなたは寝る前に', 60, PAPER, 'mm', True, a=a, bg=INK)
        c.text(960, 540, '充電器を部屋のどのコンセントへ移しますか。', 60, PAPER, 'mm', True, a=a, bg=INK)
        return
    cam = cam_lerp(WIDE, CU_CLOCK, P(t, t_look - 0.3, 0.8))
    cam = cam_lerp(cam, WIDE, P(t, t_close, 1.0))
    pr = P(t, t_reach, 1.0)
    pl = P(t, t_reach + 1.0, 0.4) * (1 - P(t, t_close, 0.6))
    ret = P(t, t_close + 0.4, 0.6)
    cpos = lerpp(CLOCK_ST, (470, 400), pl)
    st = dict(phone_at='far', screen='off', cable_far=True, clock=True, clock_at=cpos, clock_time=(23, 40),
              eyes='closed' if P(t, t_close + 0.8, 0) >= 1 else 'open')
    if pr > 0 and ret < 1:
        tgt = (cpos[0] + 10, cpos[1] + 18)
        st['hand'] = lerpp((SHOULDER[0] - 40, SHOULDER[1] + 10), tgt, pr * (1 - ret))
    bed(c, cam, st, t)


# ---------------- Part 10-3 ----------------
@part('ep04_p10_c.wav', '第五回予告', '次回：朝の最初の三十分で一日を味方につける脳科学')
def p10c(c, t):
    c.rect(260, 175, 1660, 875, fill=TEAL, r=24)
    Lc = PAPER
    c.line([(420, 560), (1500, 560)], Lc, 6)
    # mug
    c.rect(820, 400, 1000, 556, outline=Lc, w=8, r=16)
    c.arc(1010, 470, 38, 270, 90, Lc, 8)
    # steam (gentle rise)
    for i, dx in enumerate((-40, 0, 40)):
        ph = (t * 0.35 + i * 0.33) % 1.0
        REC.append(round(ph, 2))
        y0 = 380 - 120 * ph
        a = math.sin(math.pi * ph)
        pts = [(910 + dx + 10 * math.sin((y0 - k * 8) / 18.0 + i), y0 - k * 8) for k in range(9)]
        c.line(pts, mix(TEAL, PAPER, 0.9 * a), 6)
    c.text(960, 670, '次回 第5回', 40, MUST, 'mm', True, bg=TEAL)
    c.text(960, 760, '朝の最初の三十分で、一日を味方につける脳科学', 54, PAPER, 'mm', True, bg=TEAL, maxw=1300)
