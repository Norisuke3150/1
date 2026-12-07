# -*- coding: utf-8 -*-
import json, math, os
from lib import *
from room import *

ASR = json.load(open(os.environ['EP03_ASR']))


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


def part(clip, heading, sub):
    def deco(fn):
        PARTS.append(dict(clip=clip, heading=heading, sub=sub, draw=fn))
        return fn
    return deco


def room_full():
    return Room(110, 222, 1.0)


def pachin(c, rm, a):
    if a <= 0:
        return
    sz = 30 if rm.s >= 1 else 22
    x, y = rm.m(SWITCH_PT[0], SWITCH_PT[1] - 72)
    if rm.s < 1:
        y -= 4
    c.text(x, y, 'パチン', sz, MUST, 'mm', True, a=a)
    for ang in (-30, 0, 30):
        r0, r1 = 26 * rm.s, (26 + 22 * a) * rm.s
        sx, sy = rm.m(*SWITCH_PT)
        aa = math.radians(ang)
        c.line([(sx + math.cos(aa) * r0, sy + math.sin(aa) * r0), (sx + math.cos(aa) * r1, sy + math.sin(aa) * r1)], MUST, 4)


def path_to_switch(rm):
    return rm.mp(bezier((BAG_ON_BENCH[0] + 10, BENCH[2] - 70), (380, 250), (SWITCH_PT[0] - 18, SWITCH_PT[1] - 6)))


def path_to_sofa(rm):
    return rm.mp(bezier((BAG_ON_BENCH[0] + 30, BENCH[2] - 70), (900, 40), (SIT_X - 40, 330)))


def night_sink(c, t, a=1.0):
    """close-up: dark night sink, toothbrush bristles with a crescent like toothpaste"""
    c.rect(300, 170, 1620, 880, fill=INK, r=24)
    L_ = mix(INK, PAPER, 0.9)
    # mirror
    c.rect(560, 210, 1360, 520, outline=L_, w=5, r=18)
    c.line([(620, 260), (720, 360)], mix(INK, PAPER, 0.35), 4)
    c.line([(650, 250), (770, 370)], mix(INK, PAPER, 0.25), 3)
    # counter + basin
    c.rect(420, 600, 1500, 622, fill=L_)
    c.ellipse(760, 560, 1220, 640, outline=L_, w=5)
    c.line([(960, 600), (960, 540), (1040, 540), (1040, 562)], L_, 9)
    c.line([(420, 622), (420, 840)], L_, 5); c.line([(1500, 622), (1500, 840)], L_, 5)
    # cup
    c.rect(1280, 500, 1360, 600, outline=L_, w=5, r=8)
    # toothbrush lying on the counter, bristles up
    c.line([(470, 588), (690, 588)], L_, 16)
    c.rect(470, 552, 600, 584, fill=mix(INK, PAPER, 0.25), r=4)
    for i in range(9):
        x = 478 + i * 14
        c.line([(x, 584), (x, 540)], L_, 6)
    # a crescent sitting on the bristles like a dab of toothpaste
    crescent(c, 540, 488, 52, MUST, dx=0.5, dy=-0.3)


# ---------------- Part 1 ----------------
@part('ep03_p01.wav', 'あと5分が深夜1時になる夜', '頭では分かっていても体が動かない夜の正体')
def p01(c, t):
    clip = 'ep03_p01.wav'
    t_room = KW(clip, '仕事や学校') - 0.2
    if P(t, t_room, 0) < 1:
        night_sink(c, t)
        return
    rm = room_full()
    t_bag = KW(clip, '下ろした')
    t_sofa = KW(clip, 'そのまま')
    t_sink = KW(clip, '沈み込')
    t_phone = KW(clip, 'スマートフォン')
    t_5 = KW(clip, 'あと5分')
    t_20 = KW(clip, '20分')
    t_1 = KW(clip, '深夜の1時')
    t_heavy = KW(clip, '体が重く')
    # clock
    cm = 23 * 60 + 10
    cm += 25 * P(t, t_phone, 1.0)
    cm += 15 * P(t, t_20 - 0.8, 1.2)
    cm += 70 * P(t, t_1 - 1.4, 1.6)
    hl = P(t, t_1, 0.5)
    glow = P(t, t_phone + 0.6, 0.4)
    rm.draw(c, lamp=0, clock_min=cm, phone_glow=glow, clock_hl=hl)
    if hl > 0:
        x, y = rm.m(CLOCK[0], CLOCK[1] + CLOCK[2] + 34)
        c.text(x, y, '深夜1:00', 30, MUST, 'mm', True, a=hl)
    # figure
    p1 = P(t, t_room + 0.4, max(0.6, t_bag - t_room - 0.6))
    pb = P(t, t_bag, 0.5)
    p2 = P(t, t_sofa, max(0.8, t_sink - t_sofa))
    ps = P(t, t_sink, 1.2)
    pp = P(t, t_phone, 0.8)
    sl = P(t, t_heavy, 1.0)
    if p1 < 1:
        pose = walk_pose(DOOR_X, STAND_BENCH_X, p1); rm.fig(c, pose, bag=True)
        return
    if pb < 1:
        pose = pose_stand(STAND_BENCH_X, FL, K)
        hand = pose['lh']
        rm.fig(c, pose)
        bx, by = lerpp((hand[0], hand[1]), BAG_ON_BENCH, pb)
        rm.bag_at(c, bx, by)
        return
    rm.bag_at(c, *BAG_ON_BENCH)
    if p2 < 1:
        rm.fig(c, walk_pose(STAND_BENCH_X, SIT_X, p2)); return
    if ps < 1:
        rm.fig(c, pose_lerp(pose_stand(SIT_X, FL, K), pose_sit(SIT_X, 0.4), ps)); return
    base = pose_lerp(pose_sit(SIT_X, 0.4), pose_sit(SIT_X, 1.0), sl)
    ph = pose_phone(SIT_X, 0.4 + 0.6 * sl)
    rm.fig(c, pose_lerp(base, ph, pp))


# ---------------- Part 2 ----------------
@part('ep03_p02.wav', 'ソファ前に浴室のスイッチを1回押す', '座る前に浴室の照明スイッチをパチンと押すだけ')
def p02(c, t):
    clip = 'ep03_p02.wav'
    rm = room_full()
    t_in = KW(clip, '帰宅して')
    t_bag = KW(clip, 'カバンを置いたら')
    t_arrow = KW(clip, 'ソファーに座る前に')
    t_p = KW(clip, 'パチン')
    lamp = P(t, t_p, 0.25)
    rm.draw(c, lamp=lamp, clock_min=23 * 60 + 10)
    pa = P(t, t_arrow, 1.0)
    c.arrow(path_to_switch(rm), TEAL, 7, 24, prog=pa)
    p1 = P(t, t_in, max(0.6, t_bag - t_in + 0.4))
    pb = P(t, t_bag + 0.6, 0.5)
    pr = P(t, t_p - 0.9, 0.8)
    pachin(c, rm, P(t, t_p, 0.2))
    if p1 < 1:
        rm.fig(c, walk_pose(DOOR_X, STAND_BENCH_X, p1), bag=True); return
    if pb < 1:
        pose = pose_stand(STAND_BENCH_X, FL, K); rm.fig(c, pose)
        rm.bag_at(c, *lerpp(pose['lh'], BAG_ON_BENCH, pb)); return
    rm.bag_at(c, *BAG_ON_BENCH)
    pw = P(t, t_arrow + 0.3, 1.0)
    if pr <= 0:
        rm.fig(c, walk_pose(STAND_BENCH_X, STAND_SWITCH_X, pw)); return
    rm.fig(c, pose_lerp(pose_stand(STAND_SWITCH_X, FL, K), pose_reach(), pr))


# ---------------- Part 3a ----------------
def card(c, x0, y0, x1, y1, a=1.0, hl=False):
    if a <= 0:
        return
    c.rect(x0, y0, x1, y1, fill=mix(PAPER, (255, 255, 255), 0.0), outline=mix(PAPER, TEAL if hl else INK, a), w=4 if hl else 3, r=16)


H3 = '嫌いなのではなく前頭前野が疲れている'


@part('ep03_p03_a.wav', H3, 'お風呂が好きでも夜に気力が尽きる人は多い')
def p03a(c, t):
    clip = 'ep03_p03_a.wav'
    ta = P(t, 0.1, 0.5)
    tc = P(t, KW(clip, '給登器') - 0.3, 0.5)
    tb = P(t, KW(clip, 'クロスマーケティング') - 0.3, 0.5)
    # upper-left : hagukumi
    x0, y0, x1, y1 = 160, 172, 940, 500
    if ta > 0:
        card(c, x0, y0, x1, y1, ta)
        c.text(x0 + 36, y0 + 46, 'はぐくみプラス 調査（2025年）', 30, TEAL, 'lm', True, a=ta)
        c.text(x0 + 36, y0 + 92, '対象：20〜50代女性', 26, INK, 'lm', False, a=ta)
        c.text(x0 + 36, y0 + 150, '週1回以上 お風呂に入らない日がある', 30, INK, 'lm', True, a=ta)
        c.text(x0 + 36, y0 + 238, '約22.1%', 84, TEAL, 'lm', True, a=ta)
        bx0, bx1, by = x0 + 400, x1 - 40, y0 + 240
        c.rect(bx0, by - 22, bx1, by + 22, outline=mix(PAPER, INK, ta), w=3, r=6)
        fw = (bx1 - bx0) * 0.221 * P(t, KW(clip, '22') - 0.2, 0.8)
        if fw > 1:
            c.rect(bx0, by - 22, bx0 + fw, by + 22, fill=TEAL, r=6)
        c.text(bx0, by + 46, '0%', 20, INK, 'lm', False, a=ta)
        c.text(bx1, by + 46, '100%', 20, INK, 'rm', False, a=ta)
    # upper-right : cross marketing
    x0, x1 = 980, 1760
    if tb > 0:
        card(c, x0, y0, x1, y1, tb)
        c.text(x0 + 36, y0 + 46, 'クロス・マーケティング 調査（2026年）', 30, TEAL, 'lm', True, a=tb, maxw=700)
        c.text(x0 + 36, y0 + 92, 'お風呂について', 26, INK, 'lm', False, a=tb)
        bx0, bx1, by = x0 + 40, x1 - 40, y0 + 200
        pv = P(t, KW(clip, 'クロスマーケティング') + 0.6, 1.0)
        split = bx0 + (bx1 - bx0) * 0.669
        if pv > 0:
            c.rect(bx0, by - 34, lerp(bx0, split, pv), by + 34, fill=TEAL)
            c.rect(split, by - 34, lerp(split, bx1, pv) if pv < 1 else bx1, by + 34, fill=MUST) if pv > 0.99 else None
        c.rect(bx0, by - 34, bx1, by + 34, outline=mix(PAPER, INK, tb), w=3)
        pl = P(t, KW(clip, '好きと') - 0.2, 0.4)
        pm = P(t, KW(clip, '面倒と感じる') - 0.2, 0.4)
        c.text(bx0, by + 82, '好き 66.9%', 40, TEAL, 'lm', True, a=pl)
        c.text(bx1, by + 82, '面倒 33.1%', 40, INK, 'rm', True, a=pm)
        c.rect(bx1 - c.textw('面倒 33.1%', 40), by + 112, bx1, by + 118, fill=mix(PAPER, MUST, pm))
    # lower : noritz
    x0, y0, x1, y1 = 160, 532, 1760, 880
    if tc > 0:
        card(c, x0, y0, x1, y1, tc)
        c.text(x0 + 36, y0 + 46, 'ノーリツ 社内意識調査（2025年）', 30, TEAL, 'lm', True, a=tc)
        c.text(x0 + 36, y0 + 92, '対象：グループ社員530名 ／ お風呂をキャンセルした理由', 26, INK, 'lm', False, a=tc)
        rows = [('1位', '疲れて気力がない', 131, KW(clip, '1位')), ('2位', '眠気に負けた', 118, KW(clip, '2位'))]
        for i, (rk, lab, n, tt) in enumerate(rows):
            y = y0 + 170 + i * 105
            pa = P(t, tt - 0.2, 0.6)
            c.text(x0 + 36, y, rk, 34, MUST if i == 0 else INK, 'lm', True, a=pa)
            c.text(x0 + 110, y, lab, 34, INK, 'lm', True, a=pa)
            bx0 = x0 + 470
            full = 820
            wv = full * n / 131 * pa
            if wv > 1:
                c.rect(bx0, y - 26, bx0 + wv, y + 26, fill=TEAL if i == 0 else mix(PAPER, TEAL, 0.55), r=6)
            c.text(bx0 + full + 24, y, f'{n}人', 38, INK, 'lm', True, a=pa)


# ---------------- Part 3b ----------------
def brain(c, cx, cy, sc, hl=1.0):
    # side view brain, front faces left
    pts = []
    for i in range(80):
        a = 2 * math.pi * i / 80
        rx, ry = 230, 165
        x = math.cos(a) * rx
        y = math.sin(a) * ry * (0.92 if math.sin(a) > 0 else 1.0)
        if math.sin(a) > 0.3 and math.cos(a) > -0.2:
            y *= 0.82
        pts.append((cx + x * sc, cy + y * sc))
    stem = [(cx + 90 * sc, cy + 110 * sc), (cx + 120 * sc, cy + 230 * sc), (cx + 160 * sc, cy + 230 * sc), (cx + 150 * sc, cy + 110 * sc)]
    c.poly(stem, fill=PAPER, outline=INK, w=4)
    c.poly(pts, fill=PAPER)

    def fn(d, s):
        d.polygon([(x * s, y * s) for x, y in pts], fill=255)
        d.rectangle([0, 0, (cx - 70 * sc) * s, 9999], fill=0) if False else None
    if hl > 0:
        def fm(d, s):
            m_pts = [(x * s, y * s) for x, y in pts]
            d.polygon(m_pts, fill=255)
            d.rectangle([(cx - 75 * sc) * s, 0, 99999, 99999], fill=0)
        c.paste_mask(fm, mix(PAPER, TEAL, hl))
    c.poly(pts, outline=INK, w=5)
    for q in ([(-40, -150), (-20, -60), (-50, 20), (-30, 90)], [(60, -140), (90, -40), (60, 40)], [(150, -90), (170, 0), (130, 60)],
              [(-160, 40), (-80, 60), (20, 70), (120, 100)]):
        c.line([(cx + x * sc, cy + y * sc) for x, y in q], INK, 3)


@part('ep03_p03_b.wav', H3, '日中の判断の積み重ねで実行機能が消耗する')
def p03b(c, t):
    clip = 'ep03_p03_b.wav'
    # left : battery (metaphor)
    tag(c, 200, 230, '脳のバッテリー切れ（比喩）', MUST, 30)
    bx0, by0, bx1, by1 = 220, 330, 760, 560
    c.rect(bx0, by0, bx1, by1, outline=INK, w=8, r=20)
    c.rect(bx1, by0 + 75, bx1 + 34, by1 - 75, fill=INK, r=6)
    t_d0 = KW(clip, '朝から')
    t_d1 = KW(clip, '底をつき')
    lv = 5 - 4 * L(t, t_d0, max(1.0, t_d1 - t_d0))
    for i in range(5):
        fill = max(0.0, min(1.0, lv - i))
        x0 = bx0 + 22 + i * 104
        if fill > 0:
            col = MUST if lv <= 1.5 else TEAL
            c.rect(x0, by0 + 22, x0 + 88 * fill, by1 - 22, fill=col, r=8)
    # day timeline
    ty = 650
    c.line([(240, ty), (740, ty)], INK, 4)
    for x, s in ((240, '朝'), (490, '昼'), (740, '夜')):
        c.circle(x, ty, 9, fill=INK)
        c.text(x, ty + 42, s, 30, INK, 'mm', True)
    mk = lerp(240, 740, (5 - lv) / 4)
    c.poly([(mk, ty - 14), (mk - 14, ty - 38), (mk + 14, ty - 38)], fill=MUST)
    c.text(490, 770, '小さな判断が積み重なり、夜には余力が底をつく', 26, INK, 'mm', False)
    # right : prefrontal (Dr. Itao's explanation)
    a = P(t, KW(clip, '板尾') - 0.3, 0.6)
    if a > 0:
        brain(c, 1330, 440, 0.95, hl=a)
        lx, ly = 1330 - 205, 380
        c.line([(lx, ly), (1010, 250)], INK, 3)
        c.text(1000, 236, '前頭前野', 34, TEAL, 'rm', True, a=a)
        c.rect(990, 660, 1760, 860, outline=mix(PAPER, TEAL, a), w=4, r=14)
        c.text(1375, 708, '日中のストレスで交感神経が過剰に働くと', 28, INK, 'mm', False, a=a)
        c.text(1375, 756, '行動の開始・切り替えを担う実行機能が低下', 30, INK, 'mm', True, a=a)
        c.text(1375, 818, '（板生研一先生の解説より）', 24, TEAL, 'mm', True, a=a)


# ---------------- Part 4 ----------------
@part('ep03_p04.wav', '現在バイアスと報酬系の感度低下', '疲れた脳ほど今のラクな刺激に吸い寄せられる')
def p04(c, t):
    clip = 'ep03_p04.wav'
    ox, oy, gx1, gy0 = 230, 800, 1040, 250
    # fixed axes
    tag(c, 160, 205, '概念図', MUST, 26)
    c.arrow([(ox, oy), (gx1, oy)], INK, 4, 18)
    c.arrow([(ox, oy), (ox, gy0)], INK, 4, 18)
    c.text(ox + 20, gy0 - 4, '脳が感じる魅力', 26, INK, 'lm', True)
    c.text(gx1 - 4, oy + 34, '時間', 26, INK, 'rm', True)
    xn, xf = 300, 900
    c.text(xn, oy + 34, '今', 26, INK, 'mm', True)
    c.text(xf, oy + 34, '少し先', 26, INK, 'mm', True)
    c.line([(xn, oy - 8), (xn, oy + 8)], INK, 3); c.line([(xf, oy - 8), (xf, oy + 8)], INK, 3)
    t_bias = KW(clip, '現在バイアスとは')
    pc = P(t, t_bias, 2.0)
    pts = []
    for i in range(61):
        u = i / 60
        x = lerp(xn, xf, u)
        v = 1 / (1 + 9 * u)
        pts.append((x, oy - 60 - 420 * v))
    if pc > 0:
        c.line(pts[:max(2, int(61 * pc))], TEAL, 7)
    pf = P(t, KW(clip, '少し先の大きな') - 0.2, 0.6)
    ps = P(t, KW(clip, 'スマートフォンだけ') - 0.2, 0.6)
    if pf > 0:
        c.dashed([(xf, oy), (xf, oy - 400)], mix(PAPER, TEAL, pf), 4)
        c.rect(xf - 40, oy - 400, xf + 40, oy - 396, fill=mix(PAPER, TEAL, pf))
        c.text(xf, oy - 430, '本来の価値', 24, TEAL, 'mm', True, a=pf)
        pd = P(t, KW(clip, '少し先の大きな') + 1.2, 1.0)
        c.arrow([(xf + 60, oy - 390), (xf + 60, lerp(oy - 390, oy - 112, pd))], MUST, 5, 18, prog=1 if pd > 0 else 0)
        c.circle(xf, oy - 102, 14, fill=mix(PAPER, TEAL, pf))
        c.text(xf - 24, oy - 136, '風呂上がり', 30, INK, 'rm', True, a=pf)
        c.text(xf + 84, oy - 250, '割引かれて', 22, INK, 'lm', False, a=pd)
        c.text(xf + 84, oy - 220, '低く見える', 22, INK, 'lm', False, a=pd)
    if ps > 0:
        c.circle(xn, oy - 480, 16, fill=mix(PAPER, MUST, ps))
        c.text(xn + 32, oy - 482, 'スマホ（今の小さな快）', 30, INK, 'lm', True, a=ps)
    # right : schematic
    a = P(t, KW(clip, 'スバロ') - 0.3, 0.6)
    if a > 0:
        x0 = 1150
        tag(c, x0, 205, '模式図', MUST, 26, a=a)
        c.text(x0, 290, '予測不能な通知', 32, INK, 'lm', True, a=a)
        c.line([(x0, 370), (1750, 370)], mix(PAPER, INK, a), 3)
        for i, x in enumerate((1175, 1235, 1420, 1460, 1640, 1700)):
            pi = P(t, KW(clip, 'スバロ') + 0.5 + i * 0.5, 0.3)
            if pi > 0:
                c.rect(x - 16, 336, x + 16, 368, fill=mix(PAPER, MUST, pi), r=6)
                c.text(x, 352, '!', 22, PAPER, 'mm', True, bg=MUST, reg=False)
        c.arrow([(1450, 400), (1450, 470)], mix(PAPER, INK, a), 5, 20)
        # gauge
        gx, gy, gr = 1450, 690, 150
        c.arc(gx, gy, gr, 180, 360, mix(PAPER, INK, a), 6)
        for i in range(7):
            an = math.radians(180 + i * 30)
            c.line([(gx + math.cos(an) * (gr - 18), gy + math.sin(an) * (gr - 18)), (gx + math.cos(an) * gr, gy + math.sin(an) * gr)],
                   mix(PAPER, INK, a), 3)
        pn = P(t, KW(clip, '感度を鈍ら') - 0.3, 1.5)
        an = math.radians(lerp(300, 205, pn))
        c.line([(gx, gy), (gx + math.cos(an) * (gr - 30), gy + math.sin(an) * (gr - 30))], mix(PAPER, MUST if pn > 0.5 else TEAL, a), 7)
        c.circle(gx, gy, 10, fill=mix(PAPER, INK, a))
        c.text(gx, gy + 44, '報酬系の感度', 30, INK, 'mm', True, a=a)
        c.text(gx, gy - gr - 24, '感度：高', 22, INK, 'lm', False, a=a, reg=False) if False else None
        c.text(gx - gr - 10, gy + 4, '低', 24, INK, 'rm', True, a=a)
        c.text(gx + gr + 10, gy + 4, '高', 24, INK, 'lm', True, a=a)
        c.text(gx, 820, '予測不能な通知 → 報酬系の感度低下（SHRO, 2026）', 24, TEAL, 'mm', True, a=a, maxw=640)


# ---------------- Part 5 ----------------
STEPS = ['立ち上がる', '着替え用意', '脱衣', '洗髪', '洗体', '体を拭く', '乾燥']


@part('ep03_p05.wav', '重いのは作業ではなく「切り替え」', '立ち上がる瞬間と回避の安心感が壁になる')
def p05(c, t):
    clip = 'ep03_p05.wav'
    t0 = KW(clip, '立ち上がる') - 0.3
    t1 = KW(clip, 'ドライヤー')
    pre = 1 - P(t, t0 - 0.6, 0.5)
    pin = P(t, KW(clip, '一つの作業') - 0.4, 0.5)
    if pre > 0 and pin > 0:
        aa = pre * pin
        c.rect(560, 300, 1360, 560, outline=mix(PAPER, INK, aa), w=4, r=24)
        c.text(960, 395, '「お風呂に入る」', 52, INK, 'mm', True, a=aa)
        c.text(960, 475, '＝ 1つの作業？', 44, INK, 'mm', True, a=aa)
        return
    a = P(t, t0 - 0.4, 0.5)
    c.text(160, 200, '細かく分解したときの工程例（約20〜30工程の目安）', 30, INK, 'lm', True, a=a)
    cw, gap, x = 176, 38, 160
    y0, y1 = 250, 340
    for i, s in enumerate(STEPS):
        pi = P(t, t0 + (t1 - t0) * i / (len(STEPS) - 1), 0.35)
        xx = x + i * (cw + gap)
        if pi > 0:
            hl = (i == 0)
            c.rect(xx, y0, xx + cw, y1, fill=mix(PAPER, MUST, 0.22 * pi) if hl else None, outline=mix(PAPER, MUST if hl else INK, pi), w=5 if hl else 3, r=12)
            c.text(xx + cw / 2, (y0 + y1) / 2, s, 28, INK, 'mm', True, a=pi)
            if i < len(STEPS) - 1:
                c.arrow([(xx + cw + 5, (y0 + y1) / 2), (xx + cw + gap - 5, (y0 + y1) / 2)], mix(PAPER, INK, pi), 3, 12)
    pe = P(t, t1 + 0.5, 0.4)
    c.text(x + 7 * (cw + gap) - 10, (y0 + y1) / 2, '…', 40, INK, 'lm', True, a=pe)
    pf = P(t, KW(clip, '着火') - 0.5, 0.5)
    if pf > 0:
        c.arrow([(x + cw / 2, 420), (x + cw / 2, 352)], MUST, 5, 18, prog=pf)
        c.text(x + cw / 2 + 30, 410, '一番重いのはここ：切り替え（着火）の瞬間', 28, INK, 'lm', True, a=pf)
    # loop
    ta = KW(clip, '面倒だからやめよう') - 0.3
    al = P(t, ta, 0.5)
    if al > 0:
        tag(c, 160, 500, '負の強化ループ', MUST, 30, a=al)
        cx, cy, rx, ry = 1060, 690, 360, 150
        nodes = [('面倒', -90), ('回避', 0), ('一瞬ホッとする', 90), ('翌日も回避', 180)]
        tt = [ta, KW(clip, '回避すると'), KW(clip, 'ほっとして'), KW(clip, '次の夜も')]
        cur = -1
        for i, tv in enumerate(tt):
            if P(t, tv - 0.2, 0) >= 1:
                cur = i
        for i in range(4):
            a0 = math.radians(nodes[i][1] + 22); a1 = math.radians(nodes[(i + 1) % 4][1] - 22)
            if a1 < a0:
                a1 += 2 * math.pi
            arc = [(cx + math.cos(lerp(a0, a1, u / 20)) * rx, cy + math.sin(lerp(a0, a1, u / 20)) * ry) for u in range(21)]
            pa = P(t, tt[(i + 1) % 4] - 0.5, 0.5) if i < 3 else P(t, tt[3] + 1.0, 0.6)
            c.arrow(arc, mix(PAPER, INK, al), 4, 18, prog=pa)
        for i, (s, ang) in enumerate(nodes):
            nx, ny = cx + math.cos(math.radians(ang)) * rx, cy + math.sin(math.radians(ang)) * ry
            w = c.textw(s, 30) + 44
            on = (i == cur)
            vis = P(t, tt[i] - 0.3, 0.4)
            if vis <= 0:
                continue
            c.rect(nx - w / 2, ny - 34, nx + w / 2, ny + 34, fill=mix(PAPER, TEAL, vis) if on else PAPER,
                   outline=mix(PAPER, TEAL if on else INK, vis), w=4, r=30)
            c.text(nx, ny, s, 30, PAPER if on else INK, 'mm', True, a=vis, bg=TEAL if on else PAPER)


# ---------------- Part 6 ----------------
@part('ep03_p06.wav', 'ソファ着地前の「0秒着火」設計', '休むスイッチが入る前に手で行動を着火する')
def p06(c, t):
    clip = 'ep03_p06.wav'
    s = 0.56
    rb = Room(420, 180, s)
    ra = Room(420, 535, s)
    tb = KW(clip, '玄関からリビング') - 0.3
    t_wall = KW(clip, '切り替えの壁')
    ta = KW(clip, 'そこでカバン') - 0.2
    t_p = KW(clip, 'パチンと押す')
    ab = P(t, tb - 0.6, 0.5)
    aa = P(t, ta - 0.6, 0.5)
    # Before
    c.text(170, 230, 'Before', 40, INK, 'lm', True)
    c.text(170, 280, '座ってから', 26, INK, 'lm', False)
    c.text(170, 314, '入ろうとする', 26, INK, 'lm', False)
    rb.draw(c, lamp=0, clock_min=23 * 60 + 10, labels='short')
    rb.bag_at(c, *BAG_ON_BENCH)
    pw = P(t, tb, max(1.0, t_wall - tb - 1.5))
    c.dashed(path_to_sofa(rb)[:max(2, int(31 * pw))], mix(PAPER, INK, ab), 4) if pw > 0 else None
    if pw < 1:
        rb.fig(c, walk_pose(STAND_BENCH_X, SIT_X, pw))
    else:
        rb.fig(c, pose_lerp(pose_stand(SIT_X, FL, K), pose_sit(SIT_X, 0.8), P(t, tb + max(1.0, t_wall - tb - 1.5), 0.8)))
    pwall = P(t, t_wall - 0.2, 0.5)
    if pwall > 0:
        x, y = 1400, 280
        c.rect(x, y - 36, x + 340, y + 36, fill=mix(PAPER, MUST, 0.25 * pwall), outline=mix(PAPER, MUST, pwall), w=4, r=10)
        c.text(x + 170, y, '着地 → 切り替えの壁', 28, INK, 'mm', True, a=pwall)
    # After
    c.line([(170, 515), (1760, 515)], mix(PAPER, INK, 0.2), 2)
    c.text(170, 585, 'After', 40, TEAL, 'lm', True, a=max(0.35, aa))
    c.text(170, 635, '座る前に', 26, INK, 'lm', False, a=max(0.35, aa))
    c.text(170, 669, 'スイッチを押す', 26, INK, 'lm', False, a=max(0.35, aa))
    lamp = P(t, t_p, 0.25)
    ra.draw(c, lamp=lamp, clock_min=23 * 60 + 10, labels='short')
    ra.bag_at(c, *BAG_ON_BENCH)
    pa = P(t, ta + 0.5, 1.2)
    c.arrow(path_to_switch(ra), TEAL, 6, 18, prog=pa)
    pr = P(t, t_p - 0.9, 0.8)
    pw2 = P(t, ta + 0.8, 1.2)
    if pr <= 0:
        ra.fig(c, walk_pose(STAND_BENCH_X, STAND_SWITCH_X, pw2))
    else:
        ra.fig(c, pose_lerp(pose_stand(STAND_SWITCH_X, FL, K), pose_reach(), pr))
    pachin(c, ra, P(t, t_p, 0.2))
    pok = P(t, t_p + 0.4, 0.5)
    if pok > 0:
        x, y = 1400, 640
        c.rect(x, y - 36, x + 340, y + 36, fill=mix(PAPER, TEAL, pok), r=10)
        c.text(x + 170, y, '照明ON → 行動に着火', 28, PAPER, 'mm', True, a=pok, bg=TEAL)
    pt = P(t, KW(clip, '座るという') - 0.2, 0.5)
    if pt > 0:
        c.text(1570, 735, '家具の配置はそのまま', 24, INK, 'mm', False, a=pt)
        c.text(1570, 769, '変える条件は「動線」1つだけ', 24, INK, 'mm', True, a=pt)


# ---------------- Part 7 ----------------
@part('ep03_p07.wav', '「1ステップ」だけで報酬予測を書き換える', '最初のひと動作だけで脳の予測がプラスに変わる')
def p07(c, t):
    clip = 'ep03_p07.wav'
    # left
    a1 = P(t, KW(clip, '湯船') - 0.3, 0.5)
    x0, x1 = 150, 880
    if a1 > 0:
        c.rect(x0, 180, x1, 440, outline=mix(PAPER, INK, a1), w=3, r=14)
        c.text(x0 + 30, 226, '100点フルコース', 34, INK, 'lm', True, a=a1)
        for i, s in enumerate(['湯船につかる', '髪を洗う', 'ドライヤーまで']):
            c.text(x0 + 50, 290 + i * 46, '・' + s, 28, INK, 'lm', False, a=a1)
        px = P(t, KW(clip, '拒否反応') - 0.3, 0.4)
        if px > 0:
            cx, cy, r = 700, 320, 90 * px
            c.line([(cx - r, cy - r), (cx + r, cy + r)], MUST, 16)
            c.line([(cx - r, cy + r), (cx + r, cy - r)], MUST, 16)
    a2 = P(t, KW(clip, '最初の') - 0.3, 0.5)
    if a2 > 0:
        c.rect(x0, 470, x1, 860, outline=mix(PAPER, TEAL, a2), w=5, r=14)
        c.circle(x0 + 52, 520, 26, outline=mix(PAPER, TEAL, a2), w=7)
        c.text(x0 + 100, 520, '最初のひと動作だけ', 34, INK, 'lm', True, a=a2)
        for i, (s, kw) in enumerate([('服を脱ぐだけ', '服を脱ぐだけ'), ('お湯を出すだけ', 'お湯を出すだけ')]):
            pi = P(t, KW(clip, kw) - 0.3, 0.4)
            y = 600 + i * 74
            c.rect(x0 + 40, y - 30, x0 + 400, y + 30, fill=mix(PAPER, TEAL, pi), r=30)
            c.text(x0 + 220, y, s, 32, PAPER, 'mm', True, a=pi, bg=TEAL)
        pi = P(t, KW(clip, '洗面台') - 0.3, 0.4)
        c.line([(x0 + 30, 752), (x1 - 30, 752)], mix(PAPER, INK, 0.25 * pi), 2)
        c.text(x0 + 40, 790, '洗面台の応用例', 24, TEAL, 'lm', True, a=pi)
        c.text(x0 + 40, 828, '歯ブラシを濡らすだけ', 30, INK, 'lm', True, a=pi)
    # right : concept
    a3 = P(t, KW(clip, '行動活性化') - 0.3, 0.6)
    if a3 > 0:
        X0 = 960
        tag(c, X0, 205, '概念図（仕組みを示す架空の例示）', MUST, 26, a=a3)
        c.text(X0, 265, '行動活性化療法の理論モデル', 26, INK, 'lm', False, a=a3)
        ox, oy = 1080, 720
        c.line([(ox, oy), (1720, oy)], mix(PAPER, INK, a3), 4)
        c.line([(ox, oy), (ox, 300)], mix(PAPER, INK, a3), 4)
        unit = 90
        for v in range(0, 5):
            c.text(ox - 16, oy - v * unit, f'{v}', 22, INK, 'rm', False, a=a3)
            if v:
                c.line([(ox - 6, oy - v * unit), (ox + 6, oy - v * unit)], mix(PAPER, INK, a3), 2)
        c.text(ox - 16, oy - 4.6 * unit, '点', 22, INK, 'rm', False, a=a3)
        pb1 = P(t, KW(clip, '予測よりも') - 0.6, 0.6)
        pb2 = P(t, KW(clip, '上回る') - 0.4, 0.8)
        bx = [1200, 1460]
        if pb1 > 0:
            c.rect(bx[0], oy - unit * 1 * pb1, bx[0] + 140, oy, outline=INK, w=4, fill=mix(PAPER, INK, 0.12))
            c.text(bx[0] + 70, oy - unit - 30, '1点', 30, INK, 'mm', True, a=pb1)
            c.text(bx[0] + 70, oy + 34, '動く前の予測', 24, INK, 'mm', True, a=pb1)
        if pb2 > 0:
            c.rect(bx[1], oy - unit * 4 * pb2, bx[1] + 140, oy, fill=TEAL)
            c.text(bx[1] + 70, oy - unit * 4 - 30, '4点', 30, TEAL, 'mm', True, a=pb2)
            c.text(bx[1] + 70, oy + 34, '少し動いた後', 24, INK, 'mm', True, a=pb2)
        pe = P(t, KW(clip, '報酬予測') - 0.3, 0.5)
        if pe > 0:
            xx = 1640
            c.dashed([(bx[0] + 140, oy - unit), (xx, oy - unit)], mix(PAPER, INK, pe), 3)
            c.line([(xx, oy - unit), (xx, oy - 4 * unit)], MUST, 6)
            c.line([(xx - 12, oy - unit), (xx + 12, oy - unit)], MUST, 6)
            c.line([(xx - 12, oy - 4 * unit), (xx + 12, oy - 4 * unit)], MUST, 6)
            c.text(xx + 22, oy - 2.6 * unit, '+3点', 34, INK, 'lm', True, a=pe)
            c.text(xx + 22, oy - 2.6 * unit + 40, '報酬予測誤差', 20, INK, 'lm', True, a=pe)
    a4 = P(t, KW(clip, '主にうつ病') - 0.3, 0.6)
    c.text(1355, 820, '※主にうつ病を対象とした105件・13,933人の', 22, INK, 'mm', False, a=a4)
    c.text(1355, 852, '臨床試験メタ解析（2026）で有効性を確認', 22, INK, 'mm', False, a=a4)


# ---------------- Part 8 ----------------
@part('ep03_p08.wav', '入り口に「小さな快」を先置きする', '終わりの快感ではなく先頭に楽しみを置く')
def p08(c, t):
    clip = 'ep03_p08.wav'
    fl = 640
    c.line([(200, fl), (1720, fl)], INK, 5)
    # bath door (entrance)
    c.rect(810, 220, 1110, fl, fill=PAPER, outline=INK, w=5)
    c.rect(850, 270, 1070, 420, fill=mix(PAPER, INK, 0.1), outline=INK, w=3, r=6)
    c.rect(1080, 420, 1092, 470, fill=INK)
    c.text(960, 196, '浴室の入り口', 28, INK, 'mm', True)
    tp = KW(clip, '先頭に')
    pa = P(t, tp - 0.3, 0.5)
    if pa > 0:
        c.text(960, 690, '入る前の「先頭」に置く', 26, MUST, 'mm', True, a=pa)
    # bath salt (left)
    p1 = P(t, KW(clip, '入浴剤') - 0.4, 0.5)
    if p1 > 0:
        c.rect(560, 520, 700, fl, outline=mix(PAPER, INK, p1), w=4)
        c.rect(585, 440, 675, 520, fill=mix(PAPER, MUST, p1), outline=mix(PAPER, INK, p1), w=4, r=8)
        c.text(630, 480, 'Bath', 20, INK, 'mm', True, a=p1, bg=MUST, reg=False)
        c.text(630, 400, '香りの入浴剤', 26, INK, 'mm', True, a=p1)
    p2 = P(t, KW(clip, 'スピーカー') - 0.5, 0.5)
    if p2 > 0:
        c.rect(330, 520, 470, fl, outline=mix(PAPER, INK, p2), w=4)
        c.rect(355, 430, 445, 520, fill=mix(PAPER, TEAL, p2), r=18)
        c.circle(400, 475, 24, outline=PAPER, w=5)
        for r in (40, 58):
            c.arc(400, 475, r + 20, -40, 40, mix(PAPER, TEAL, p2), 4)
        c.text(400, 390, '防水スピーカー', 26, INK, 'mm', True, a=p2)
    p3 = P(t, KW(clip, '関節照明') - 0.4, 0.5)
    if p3 > 0:
        lx = 1330
        c.line([(lx, fl), (lx, 360)], mix(PAPER, INK, p3), 6)
        c.line([(lx - 50, fl), (lx + 50, fl)], mix(PAPER, INK, p3), 8)
        c.poly([(lx - 60, 360), (lx + 60, 360), (lx + 38, 290), (lx - 38, 290)], fill=mix(PAPER, MUST, p3), outline=mix(PAPER, INK, p3), w=4)
        for ang in (200, 230, 270, 310, 340):
            a_ = math.radians(ang)
            c.line([(lx + math.cos(a_) * 90, 320 + math.sin(a_) * 70), (lx + math.cos(a_) * 120, 320 + math.sin(a_) * 95)], mix(PAPER, MUST, p3), 4)
        c.text(lx, 236 - 10, '間接照明', 26, INK, 'mm', True, a=p3)
    # flow
    p4 = P(t, KW(clip, '38度') - 0.3, 0.6)
    if p4 > 0:
        chips = ['38〜40℃のぬるめのお湯', '副交感神経が優位に', '深部体温が下がる', '自然な眠気']
        tag(c, 160, 800, '概念図', MUST, 24, a=p4)
        x = 300
        tc = [KW(clip, '38度'), KW(clip, '副交感'), KW(clip, '深部体温'), KW(clip, '眠気')]
        for i, s in enumerate(chips):
            pi = P(t, tc[i] - 0.3, 0.4)
            w = c.textw(s, 28) + 40
            c.rect(x, 770, x + w, 830, fill=mix(PAPER, TEAL if i == 3 else PAPER, pi), outline=mix(PAPER, TEAL, pi), w=3, r=30)
            c.text(x + w / 2, 800, s, 28, PAPER if i == 3 else INK, 'mm', True, a=pi, bg=TEAL if i == 3 else PAPER)
            x += w
            if i < 3:
                c.arrow([(x + 8, 800), (x + 52, 800)], mix(PAPER, INK, pi), 4, 14)
                x += 60
        c.text(1760, 862, '（板生研一先生の解説より）', 22, INK, 'rm', False, a=p4)


# ---------------- Part 9 ----------------
@part('ep03_p09.wav', '最低ラインを決めて自責を断つ', 'ゼロにしない最低ラインがあれば自己嫌悪を防げる')
def p09(c, t):
    clip = 'ep03_p09.wav'
    a0 = P(t, KW(clip, '完璧に') - 0.3, 0.5)
    if a0 > 0:
        c.rect(160, 180, 620, 300, outline=mix(PAPER, INK, a0), w=3, r=14)
        px = P(t, KW(clip, '自分を責める') + 0.3, 0.4)
        if px > 0:
            c.line([(250, 190), (530, 290)], mix(PAPER, MUST, px), 12)
            c.line([(250, 290), (530, 190)], mix(PAPER, MUST, px), 12)
        c.text(390, 240, '100点か0点か', 40, INK, 'mm', True, a=a0)
    a1 = P(t, KW(clip, '最低ライン') - 0.3, 0.5)
    if a1 > 0:
        c.arrow([(650, 240), (760, 240)], mix(PAPER, TEAL, a1), 6, 20)
        c.text(790, 240, 'あらかじめ決めた最低ラインへ切り替える', 34, TEAL, 'lm', True, a=a1)
    items = [('①', '首から下だけ', '1分シャワー', '髪は洗わずシャワーキャップ', '首から下'),
             ('②', '大判からだふきシート', '＋ドライシャンプー', '限界の日', '大判'),
             ('③', '水で10秒うがい', '', '歯みがきもできない夜', 'コップ一杯')]
    for i, (n, l1, l2, note, kw) in enumerate(items):
        pi = P(t, KW(clip, kw) - 0.4, 0.5)
        if pi <= 0:
            continue
        x0 = 160 + i * 540
        c.rect(x0, 340, x0 + 500, 600, outline=mix(PAPER, TEAL, pi), w=4, r=16)
        c.circle(x0 + 56, 400, 30, fill=mix(PAPER, TEAL, pi))
        c.text(x0 + 56, 400, n[0] if False else str(i + 1), 32, PAPER, 'mm', True, a=pi, bg=TEAL)
        c.text(x0 + 104, 400, note, 24, TEAL, 'lm', True, a=pi)
        c.text(x0 + 250, 480, l1, 34, INK, 'mm', True, a=pi, maxw=460)
        if l2:
            c.text(x0 + 250, 535, l2, 34, INK, 'mm', True, a=pi, maxw=460)
    a2 = P(t, KW(clip, '90分') - 0.3, 0.5)
    if a2 > 0:
        c.rect(160, 640, 700, 870, outline=mix(PAPER, TEAL, a2), w=3, r=14)
        c.text(430, 715, '日中90分ごとの小休止', 32, INK, 'mm', True, a=a2)
        c.text(430, 775, '（個人差のある', 24, INK, 'mm', False, a=a2)
        c.text(430, 813, '実践上の目安）', 24, INK, 'mm', False, a=a2)
    a3 = P(t, KW(clip, '数日から') - 0.3, 0.5)
    if a3 > 0:
        c.rect(740, 640, 1760, 870, fill=mix(PAPER, MUST, 0.14 * a3), outline=mix(PAPER, MUST, a3), w=5, r=14)
        c.text(780, 690, '注意', 30, INK, 'lm', True, a=a3)
        c.text(780, 750, '数日〜1週間以上にわたりセルフケアがまったくできず、', 28, INK, 'lm', False, a=a3, maxw=950)
        c.text(780, 800, '入浴を思うだけで動悸や涙が出る場合は医療機関へ', 28, INK, 'lm', True, a=a3, maxw=950)


# ---------------- Part 10-1 ----------------
def icon_door(c, cx, cy, col):
    c.rect(cx - 45, cy - 70, cx + 45, cy + 70, outline=col, w=5)
    c.circle(cx + 28, cy + 4, 6, fill=col)
    c.line([(cx - 90, cy + 70), (cx + 90, cy + 70)], col, 5)


def icon_sink(c, cx, cy, col):
    c.rect(cx - 55, cy - 80, cx + 55, cy - 10, outline=col, w=4, r=8)
    c.rect(cx - 75, cy + 5, cx + 75, cy + 15, fill=col)
    c.rect(cx - 65, cy + 15, cx + 65, cy + 70, outline=col, w=4)
    c.line([(cx, cy + 5), (cx, cy - 4), (cx + 16, cy - 4)], col, 4)
    c.rect(cx + 40, cy - 22, cx + 58, cy + 5, outline=col, w=3)


def icon_bath(c, cx, cy, col):
    c.rect(cx - 80, cy - 10, cx + 80, cy + 50, outline=col, w=5, r=14)
    c.line([(cx - 60, cy + 50), (cx - 60, cy + 66)], col, 5); c.line([(cx + 60, cy + 50), (cx + 60, cy + 66)], col, 5)
    c.line([(cx - 60, cy - 10), (cx - 60, cy - 60), (cx - 35, cy - 60)], col, 5)
    c.rect(cx + 70, cy - 70, cx + 92, cy - 40, outline=col, w=3, r=3)


@part('ep03_p10_a.wav', '今夜チェックする3か所', '玄関・洗面台・浴室の3か所を整えておく')
def p10a(c, t):
    clip = 'ep03_p10_a.wav'
    tt = [KW(clip, '玄関です'), KW(clip, '洗面台です'), KW(clip, '浴室です')]
    data = [('玄関', icon_door, ['カバン置き場から', '浴室への動線を空ける']),
            ('洗面台', icon_sink, ['着替えとタオルを定位置に', '補助：歯ブラシとコップ']),
            ('浴室', icon_bath, ['スイッチ横に', '入浴剤とタオルを1組'])]
    cur = -1
    for i, tv in enumerate(tt):
        if P(t, tv - 0.6, 0) >= 1:
            cur = i
    for i, (name, ic, lines) in enumerate(data):
        x0 = 160 + i * 550
        x1 = x0 + 500
        on = P(t, tt[i] - 0.6, 0.4)
        act = (i == cur)
        a = 0.35 + 0.65 * on
        c.rect(x0, 180, x1, 870, fill=mix(PAPER, TEAL, 0.10) if act else None, outline=mix(PAPER, TEAL if act else INK, a), w=6 if act else 3, r=18)
        c.circle(x0 + 60, 240, 32, fill=mix(PAPER, TEAL, a))
        c.text(x0 + 60, 240, str(i + 1), 34, PAPER, 'mm', True, bg=TEAL, reg=False)
        c.text(x0 + 110, 240, name, 44, INK, 'lm', True, a=a)
        ic(c, x0 + 250, 440, mix(PAPER, INK, a))
        for j, l in enumerate(lines):
            c.text(x0 + 250, 640 + j * 56, l, 30, INK, 'mm', j == 0, a=a, maxw=450)
        if P(t, tt[i] + 2.5, 0) >= 1 and i < cur:
            c.line([(x1 - 80, 240), (x1 - 62, 260), (x1 - 30, 222)], TEAL, 8)


# ---------------- Part 10-2 ----------------
@part('ep03_p10_b.wav', '重たい夜を動かす最初のスイッチ', '今夜ソファに座る前にどのスイッチを押しますか')
def p10b(c, t):
    clip = 'ep03_p10_b.wav'
    tq = KW(clip, '今夜あなた') - 0.4
    if P(t, tq, 0) >= 1:
        a = P(t, tq, 0.6)
        c.rect(260, 190, 1660, 860, fill=mix(PAPER, INK, a), r=24)
        c.text(960, 380, '今夜、ソファに座る前に', 58, PAPER, 'mm', True, a=a, bg=INK)
        c.text(960, 480, 'どのスイッチを1回押してみますか？', 58, PAPER, 'mm', True, a=a, bg=INK)
        # switch icon
        c.rect(915, 580, 1005, 720, fill=mix(INK, PAPER, a), r=12)
        pn = P(t, tq + 1.2, 0.3)
        c.rect(940, 600 + 40 * pn, 980, 660 + 40 * pn, fill=mix(INK, MUST if pn > 0.5 else INK, a), r=6)
        return
    rm = room_full()
    t_bag = KW(clip, 'カバンを置いた')
    t_arrow = KW(clip, '倒れ込む前')
    t_p = KW(clip, 'パチン')
    t_in = KW(clip, '仕事や学校') - 0.2
    lamp = P(t, t_p, 0.25)
    rm.draw(c, lamp=lamp, clock_min=23 * 60 + 10)
    c.arrow(path_to_switch(rm), TEAL, 7, 24, prog=P(t, t_arrow, 1.0))
    pachin(c, rm, P(t, t_p, 0.2))
    p1 = P(t, t_in, max(0.6, t_bag - t_in))
    pb = P(t, t_bag + 0.3, 0.5)
    pr = P(t, t_p - 0.9, 0.8)
    if p1 < 1:
        rm.fig(c, walk_pose(DOOR_X, STAND_BENCH_X, p1), bag=True); return
    if pb < 1:
        pose = pose_stand(STAND_BENCH_X, FL, K); rm.fig(c, pose)
        rm.bag_at(c, *lerpp(pose['lh'], BAG_ON_BENCH, pb)); return
    rm.bag_at(c, *BAG_ON_BENCH)
    pw = P(t, t_arrow + 0.2, 1.0)
    if pr <= 0:
        rm.fig(c, walk_pose(STAND_BENCH_X, STAND_SWITCH_X, pw)); return
    rm.fig(c, pose_lerp(pose_stand(STAND_SWITCH_X, FL, K), pose_reach(), pr))


# ---------------- Part 10-3 ----------------
@part('ep03_p10_c.wav', '次回 第4回予告', '次回：スマホと夜更かしを手放す脳科学')
def p10c(c, t):
    c.rect(260, 175, 1660, 875, fill=INK, r=24)
    Lc = mix(INK, PAPER, 0.9)
    # pillow
    c.rect(560, 300, 1000, 470, outline=Lc, w=6, r=70)
    c.line([(610, 345), (650, 330)], mix(INK, PAPER, 0.4), 4)
    # futon edge
    c.line([(420, 520), (1500, 520)], Lc, 5)
    # phone by the pillow
    px0, py0, px1, py1 = 1100, 230, 1250, 500
    c.rect(px0, py0, px1, py1, outline=Lc, w=6, r=20)
    c.rect(px0 + 14, py0 + 30, px1 - 14, py1 - 30, fill=mix(INK, PAPER, 0.12), r=8)
    # small hourglass on screen
    hx, hy = (px0 + px1) / 2, (py0 + py1) / 2
    c.line([(hx - 34, hy - 70), (hx + 34, hy - 70)], Lc, 5)
    c.line([(hx - 34, hy + 70), (hx + 34, hy + 70)], Lc, 5)
    c.poly([(hx - 28, hy - 64), (hx + 28, hy - 64), (hx + 4, hy - 4), (hx + 4, hy + 4), (hx + 28, hy + 64), (hx - 28, hy + 64), (hx - 4, hy + 4), (hx - 4, hy - 4)], outline=Lc, w=4)
    p = L(t, 0.5, 24)
    top = 0.85 * (1 - p)
    if top > 0.02:
        yy = hy - 6 - 52 * top
        wv = 6 + 22 * top
        c.poly([(hx - wv, yy), (hx + wv, yy), (hx + 3, hy - 6), (hx - 3, hy - 6)], fill=MUST)
    bot = 0.85 * p
    if bot > 0.02:
        c.poly([(hx - 28 + 0, hy + 62), (hx + 28, hy + 62), (hx + 6 + 18 * (1 - bot), hy + 62 - 52 * bot), (hx - 6 - 18 * (1 - bot), hy + 62 - 52 * bot)], fill=MUST)
    if 0.02 < p < 0.98:
        c.line([(hx, hy - 2), (hx, hy + 60)], MUST, 2)
    c.text(960, 650, '次回 第4回', 40, MUST, 'mm', True, bg=INK)
    c.text(960, 740, 'スマートフォンと夜更かしの手放し方', 60, PAPER, 'mm', True, bg=INK, maxw=1300)
