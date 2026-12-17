"""EP1 v4 STORYBOARD (16 Dec 2026): one still per beat P1-P24 of skills/library/scenarios/longs/ep1/script.md,
each with its script line + a short Persian note, on boards of 4 (phone-readable). For HIS review BEFORE any voice credit.
Run: python3 ep1_v4_board.py - OUT_DIR [P14,P15]   (17 Dec: animation only, NO real clips - rule 5.6b)
The panel functions are the first draft of the v4 shots (same parts: kit_v4).
"""
import math, os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))
from style_e import *
import kit_v4 as K

cast5.POSES['bedsad'] = dict(cast5.POSES['sit'], chair=False, tilt=16)
cast5.POSES['bedreach'] = dict(cast5.POSES['sitreach'], chair=False)
T = 1.3                                            # fixed noise time for stills

def half(a, b, xa=None, xb=None):
    """two shots side by side (a montage beat in one still); xa / xb = left edge of each crop (default centre)"""
    fr = np.zeros((H, W, 3), np.float32)
    w = W // 2 - 4; x0 = (W - w) // 2                      # crop, no squash
    xa = x0 if xa is None else xa; xb = x0 if xb is None else xb
    fr[:, :w] = a[:, xa:xa + w]; fr[:, W // 2 + 4:] = b[:, xb:xb + w]
    return fr

def quad(a, b, c, d):
    fr = np.zeros((H, W, 3), np.float32); w, h = W // 2 - 4, H // 2 - 4
    for im, (x, y) in zip((a, b, c, d), ((0, 0), (W // 2 + 4, 0), (0, H // 2 + 4), (W // 2 + 4, H // 2 + 4))):
        fr[y:y + h, x:x + w] = cv2.resize(im, (w, h))
    return fr

def fin(fr, real=None):
    fr = finish(fr, 0.1, beat=False)
    if real: K.real_mark(fr, real)
    return fr

def desk_note(fr, x, y, labels, w=150, h=105):
    """an open notebook lying on the desk (two pages)"""
    for i, s in enumerate(labels):
        x0 = x + i * (w + 6)
        cv2.fillPoly(fr, [np.array([[x0 + 14, y - h], [x0 + w + 14, y - h], [x0 + w, y], [x0, y]], np.int32)], (196, 226, 240), cv2.LINE_AA)
        if s: paste(fr, text_img(s, 30, handw=True, col=K.INK), x0 + w / 2 + 6, y - h + 28)

# ---------------- panels ----------------
def p1(c):
    fr = np.zeros((H, W, 3), np.float32)
    K.notebook_pov(fr, [('RULE: 90 MIN A DAY - PHONE IN ANOTHER ROOM', 52, None), ('DAY 2 / 66', 120, None)], reveal=0.72)
    return fin(fr)

def p2(c):
    fr = bg_of('desk').copy()
    rrect(fr, 1032, 442, 1388, 638, (120, 150, 170), 4); text(fr, '58:12', 1210, 540, 70, weight='Bold', col=(250, 250, 250))
    dee(fr, T, 'sitreach', 'calm', 900, FLOOR)
    K.sticky(fr, 640, 330, 'DAY 2', 130)
    return fin(K.dream(fr, 1.0))

def p3(c):
    fr = bg_of('hall').copy(); K.washer(fr, 170); K.puddle(fr, 420, 930)
    sl, sr = K.shoulders(1180, 960, 760, -40)
    K.shadow_man(fr, T, 1180, 960, 760, lean=-40, arms={'l': []})
    dee(fr, T, 'idle', 'shock', 840, FLOOR)
    K.shadow_arm(fr, T, sl, [(1010, 400), (950, 410), (905, 455)], 760)
    return fin(K.grade(fr, 0.95, cold=0.2))

def p4(c):
    a = bg_of('hall').copy(); K.washer(a, 170); K.box(a, 1000); dee(a, T, 'reach', 'determined', 1500, FLOOR); a = finish(a, 0.1, beat=False)
    b = bg_of('desk').copy(); clock(b, 960, 500, 220, 12, 0); b = finish(b, 0.1, beat=False)
    r = bg_of('desk').copy(); monitor(r, '00:30', glow=True); dee(r, T, 'sitreach', 'tired', 900, FLOOR); r = finish(r, 0.1, beat=False)
    d = np.zeros((H, W, 3), np.float32); K.notebook_pov(d, [('URGES:  |  |  |', 110, None), ('FOCUS 3 / 10', 120, None)], hand=False); d = finish(d, 0.1, beat=False)
    return quad(a, b, r, d)

def p5(c):
    fr = bg_of('deskeve').copy(); desk_note(fr, 1060, 700, ['DAY 2', ''])
    sl, sr = K.shoulders(1180, 905, 820, -120)
    K.shadow_man(fr, T, 1180, 905, 820, lean=-120, arms={'r': []})
    dee(fr, T, 'sitthink', 'tired', 820, FLOOR)
    K.shadow_arm(fr, T, sr, [(1260, 470), (1210, 600), (1140, 660)], 820)
    return fin(K.grade(fr, 0.85, cold=0.4))

def p6(c):
    fr = bg_of('bed').copy(); clock(fr, 1650, 230, 44, 8, 10); K.sticky(fr, 1140, 420, 'DAY 3', 140, 5)
    dee(fr, T, 'bedphone', 'sad:d', 840, FLOOR)
    K.scribble(fr, T, 880, 250, 90, 42)
    return fin(fr)

def p7(c):
    fr = bg_of('bed').copy(); clock(fr, 1650, 230, 44, 8, 25); K.sticky(fr, 1140, 420, 'DAY 3', 140, 5)
    K.shadow_man(fr, T, 470, 905, 860, lean=260, arms={'r': [(720, 520), (760, 470)]})
    dee(fr, T, 'bedphone', 'sad:d', 840, FLOOR)
    K.threads(fr, [[(850, 250), (1100, 160), (1500, 300), (1700, 600), (1300, 820), (700, 700), (500, 400), (860, 230)]], 5)
    return fin(fr)

def p8(c):
    fr = bg_of('bed').copy() * 0.8
    paths = [K.thread_path(s, (700, 420), (60, 120, 1860, 960), 9) for s in range(9)]
    K.threads(fr, paths, 4, 0.9)
    clock(fr, 300, 260, 110, 9, 10)
    for a in np.linspace(0.2, 5.8, 7): cv2.ellipse(fr, (300, 260), (130, 130), 0, math.degrees(a) - 90, math.degrees(a) - 75, (90, 90, 230), 3, cv2.LINE_AA)
    K.closeup(fr, 'tired', 1150, 560, 330)
    return fin(K.grade(fr, 0.9, cold=0.4))

def p9(c):
    fr = bg_of('desk').copy() * 0.85
    K.chair(fr, 1350)
    K.shadow_man(fr, T, 1350, 905, 700, lean=-60)
    desk_note(fr, 800, 700, ['DAY 2', 'DAY 3'], 170, 115)
    dee(fr, T, 'sad', 'sad', 470, FLOOR)
    return fin(K.grade(fr, 0.85, cold=0.5))

def p10(c):
    fr = bg_of('bednight').copy() * 0.55
    paths = [K.thread_path(s + 40, (760, 600), (200, 300, 1500, 980), 8) for s in range(16)]
    K.threads(fr, paths, 4, 0.75, glow=0.6)
    sl, sr = K.shoulders(820, 960, 1000, 60)
    K.shadow_man(fr, T, 820, 960, 1000, lean=60, arms={'l': [], 'r': []}, glow=0.8)
    dee(fr, T, 'bedsad', 'sad:d', 760, FLOOR)
    K.shadow_arm(fr, T, sl, [(520, 560), (600, 700), (790, 720)], 1000, glow=0.7)
    K.shadow_arm(fr, T, sr, [(1060, 560), (980, 690), (820, 700)], 1000, glow=0.7)
    return fin(K.grade(fr, 0.75, cold=1.0))

def p11(c):
    fr = np.zeros((H, W, 3), np.float32)
    K.card(fr, 'People wrote down their worries for 10 days.\nAbout 91% never came true.', 74)
    paste(fr, text_img('LaFreniere & Newman, 2020', 34, 'SemiBold', (150, 150, 155)), W / 2, 820)
    return fin(fr)

def p12(c):
    a = bg_of('bed').copy() * 0.8
    paths = [K.thread_path(s + 40, (760, 600), (200, 300, 1500, 980), 8) for s in range(10)]
    K.threads(a, paths, 4, 0.6)
    dee(a, T, 'reach', 'think', 860, FLOOR)
    K.threads(a, [[(1000, 560), (1080, 520), (1160, 560), (1220, 500)]], 7, 1.0, glow=1.4)
    a = finish(a, 0.1, beat=False)
    b = np.zeros((H, W, 3), np.float32)
    K.notebook_pov(b, [('DID IT HAPPEN,', 74, None), ('OR IS IT ONLY IN MY HEAD?', 74, None)], reveal=0.85)
    b = finish(b, 0.1, beat=False)
    return half(a, b, xb=250)

def p13(c):
    fr = bg_of('bed').copy() * 0.9
    paths = [K.thread_path(s + 40, (760, 600), (200, 300, 1500, 980), 6) for s in range(4)]
    K.threads(fr, paths, 4, 0.35)
    for s in range(6):                                                        # snapped pieces falling
        r = np.random.default_rng(s); x, y = r.uniform(300, 1600), r.uniform(250, 800)
        K.threads(fr, [[(x, y), (x + 50, y + 25), (x + 90, y + 10)]], 4, 0.5)
    K.shadow_man(fr, T, 380, 905, 520, lean=40, glow=0.8)
    dee(fr, T, 'idle', 'determined', 1000, FLOOR)
    return fin(fr)

def monitor(fr, s, x0=1032, y0=442, x1=1388, y1=638, glow=False):
    """the desk monitor with the timer on it (animated, never a real screen)"""
    rrect(fr, x0, y0, x1, y1, (120, 150, 170), 4)
    if glow: rrect(fr, x0 + 10, y0 + 10, x1 - 10, y1 - 10, (150, 175, 190), 4)
    text(fr, s, (x0 + x1) / 2, (y0 + y1) / 2, 70, weight='Bold', col=(250, 250, 250))

def door_light(fr, k=1.0, col=(235, 120, 200)):
    """phone light leaking from under the hall door (the phone is in the other room)"""
    g = np.zeros_like(fr); cv2.rectangle(g, (1366, FLOOR - 10), (1544, FLOOR), col, -1)
    cv2.ellipse(g, (1455, FLOOR + 10), (260, 40), 0, 180, 360, col, -1, cv2.LINE_AA)
    g = cv2.GaussianBlur(g, (0, 0), 18); fr += g * 0.9 * k

def p14(c):
    fr = bg_of('hall').copy()
    K.shadow_man(fr, T, 1700, 905, 640, lean=-40, alpha=0.9, glow=0.8)
    dee(fr, T, 'phone', 'determined', 1180, FLOOR)
    return fin(K.grade(fr, 0.95, cold=0.2))

def p15(c):
    a = bg_of('desk').copy(); monitor(a, '90:00', glow=True); dee(a, T, 'sitreach', 'determined', 900, FLOOR)
    a = finish(a, 0.1, beat=False)
    b = np.zeros((H, W, 3), np.float32)
    K.notebook_pov(b, [('DAY 3 / 66', 100, None), ('URGES:', 100, None)], reveal=0.8)
    b = finish(b, 0.1, beat=False)
    return half(a, b, xb=250)

def p16(c):
    a = bg_of('desk').copy(); monitor(a, '58:12'); dee(a, T, 'sitreach', 'calm', 900, FLOOR)
    a = finish(K.dream(a, 1.0), 0.1, beat=False)
    b = bg_of('desk').copy(); monitor(b, '41:07', glow=True); dee(b, T, 'sitreach', 'determined', 900, FLOOR)
    K.shadow_man(b, T, 1300, 905, 300, lean=10, glow=0.7)
    b = finish(K.grade(b, 1.05, warm=0.5), 0.1, beat=False)
    return half(a, b)

def p17(c):
    fr = bg_of('hall').copy() * 0.8; door_light(fr, 1.0)
    K.shadow_man(fr, T, 1455, 905, 860, lean=-160, arms={'l': [(1050, 560), (850, 600), (700, 640)]})
    dee(fr, T, 'think', 'tired', 520, FLOOR)
    return fin(K.grade(fr, 0.9, cold=0.3))

def p18(c):
    a = bg_of('hall').copy() * 0.85; door_light(a, 0.6)
    K.shadow_man(a, T, 1470, 905, 420, lean=-20, glow=0.8)
    dee(a, T, 'reach', 'determined', 1000, FLOOR)
    a = finish(K.grade(a, 0.9, cold=0.2), 0.1, beat=False)
    b = np.zeros((H, W, 3), np.float32)
    K.notebook_pov(b, [('DAY 3 / 66', 100, None), ('URGES:  |  |', 100, None)], reveal=0.95)
    b = finish(b, 0.1, beat=False)
    return half(a, b, xa=600, xb=250)

def p19(c):
    fr = np.zeros((H, W, 3), np.float32)
    K.notebook_pov(fr, [('DAY 3 / 66', 90, None), ('120 MIN   URGES 2', 90, None), ('FOCUS 3 / 10', 90, None)], hand=False)
    cv2.ellipse(fr, (405, 385), (95, 58), -3, 0, 340, (60, 50, 50), 5, cv2.LINE_AA)
    K.shadow_man(fr, T, 1560, 830, 330, lean=-30, glow=0.9)
    return fin(fr)

def p20(c):
    fr = np.zeros((H, W, 3), np.float32)
    K.notebook_pov(fr, [('DAY 2 / 66', 100, None), ('90 MIN', 90, None), ('written a day late', 80, (150, 40, 40))], reveal=0.9)
    return fin(fr)

def p21(c):
    a = bg_of('hall').copy(); dee(a, T, 'phone', 'happy', 1250, FLOOR)
    a = finish(K.grade(a, 1.12, warm=0.8), 0.1, beat=False)
    b = bg_of('desk').copy(); rrect(b, 1032, 442, 1388, 638, (120, 150, 170), 4); text(b, '00:00', 1210, 540, 70, weight='Bold', col=(250, 250, 250))
    dee(b, T, 'idle', 'happy', 900, FLOOR)
    for i in range(3): cv2.circle(b, (1010, 640), 14 + i * 7, (36, 36, 226), 3, cv2.LINE_AA)     # rolled-up thread in his hand
    b = finish(K.grade(b, 1.12, warm=0.8), 0.1, beat=False)
    return half(a, b)

def p22(c):
    fr = bg_of('bednight').copy() * 0.8; clock(fr, 1650, 230, 44, 23, 30)
    dee(fr, T, 'bedreach', 'calm', 840, FLOOR)
    K.shadow_man(fr, T, 380, 790, 230, lean=30, eyes=0.45, glow=0.9)
    cv2.line(fr, (1130, 640), (1130, 745), (60, 60, 66), 6); cv2.ellipse(fr, (1130, 630), (50, 26), 0, 0, 360, (90, 140, 190), -1, cv2.LINE_AA)  # bedside lamp
    return fin(fr)

def p23(c):
    fr = np.zeros((H, W, 3), np.float32); K.card(fr, 'DID IT HAPPEN,\nOR IS IT ONLY IN YOUR HEAD?', 92); return fin(fr)

def p24(c):
    fr = np.zeros((H, W, 3), np.float32) + 14
    lg = cv2.imread(os.path.join(HERE, '..', '..', '..', 'media', 'channel', 'logo.png')).astype(np.float32)
    lg = cv2.resize(lg, (420, 420)); m = np.zeros((420, 420), np.float32); cv2.circle(m, (210, 210), 205, 1, -1, cv2.LINE_AA)
    sub = fr[250:670, 750:1170]; sub[:] = sub * (1 - m[..., None]) + lg * m[..., None]
    for x in (170, 1350): rrect(fr, x, 300, x + 400, 525, (60, 60, 66), 18); text(fr, 'NEXT VIDEO', x + 200, 412, 34, weight='Bold', col=(200, 200, 205))
    text(fr, 'Voidmind_SRD', W / 2, 730, 54, weight='Bold'); text(fr, 'DAY 4 is next.', W / 2, 800, 38, weight='SemiBold', col=(180, 180, 185))
    return fin(fr)

# beat, time, english line(s), persian note
BEATS = [
    (p1, 'P1', '0:00', '(no words)', 'POV: دست خودت در دفتر می‌نویسد DAY 2 / 66، زیر قانون. بدون صدا، فقط صدای خودکار.'),
    (p2, 'P2', '0:03', '(no words)', 'رؤیا، کم‌رنگ و گرم: پشت میز آفتابی، تایمر روشن، اتاق آرام، هیولا نیست.'),
    (p3, 'P3', '0:06', 'SHADOW: "We can\'t work like this. Not today."', 'لباسشویی خراب، آب روی زمین. هیولا از پشت سرش بلند می‌شود و دست می‌گذارد روی شانه‌اش.'),
    (p4, 'P4', '0:10', '(no words)', 'مونتاژ سریع: جعبه‌ی ماشین نو، ساعت ۱۲، تایمر فقط ۳۰ دقیقه و Dee خسته، سه خط وسوسه، FOCUS 3/10.'),
    (p5, 'P5', '0:18', 'SHADOW: "Skip the page. Nobody\'s counting."', 'شب. صفحه‌ی DAY 2 خالی است. دست بلند هیولا آرام دفتر را می‌بندد.'),
    (p6, 'P6', '0:28', '(no words)', 'صبح روز ۳، یادداشت DAY 3 روی دیوار. گوشی خاموش در دستش. خط‌خطی قرمز = دعوا (بی‌اسم، بی‌آدم).'),
    (p7, 'P7', '0:33', 'SHADOW: "Play it again. Just once."', 'نخ قرمز از سرش بیرون می‌آید و دور اتاق می‌چرخد. هیولا خم شده در گوشش.'),
    (p8, 'P8', '0:40', '(no words)', 'حلقه‌ی تکرار: نخ‌ها هر بار بیشتر و سریع‌تر، عقربه یک ساعت کامل می‌چرخد، صورت خسته.'),
    (p9, 'P9', '0:55', 'SHADOW: "Wait until your head is quiet."', 'دو صفحه‌ی خالی کنار هم (DAY 2 و DAY 3). هیولا روی صندلی خود او نشسته.'),
    (p10, 'P10', '1:05', 'SHADOW: "Shh. We can\'t work like this. Rest today."', 'پایین‌ترین نقطه: تاریک‌ترین و سردترین فریم، موسیقی تقریباً قطع. هیولا در بزرگ‌ترین اندازه بغلش می‌کند.'),
    (p11, 'P11', '1:20', '(card, no voice)', 'کارت سیاه ۲ ثانیه: آمار تحقیق. منبع کامل در توضیحات.'),
    (p12, 'P12', '1:26', 'DEE: "Did this happen?"', 'نقطه‌ی چرخش: یک نخ را از توده بیرون می‌کشد و نگاهش می‌کند. روی کاغذ سؤال را می‌نویسد.'),
    (p13, 'P13', '1:34', 'DEE: "No."', 'نخ‌ها یکی‌یکی پاره و محو می‌شوند. اتاق خالی می‌شود، هیولا کوچک‌تر.'),
    (p14, 'P14', '1:42', '(no words)', 'Dee گوشی به دست به سمت در می‌رود تا آن را در اتاق دیگر بگذارد. هیولا دم در ایستاده، از کنارش رد می‌شود.'),
    (p15, 'P15', '1:50', '(no words)', 'تایمر 90:00 روی مانیتور شروع می‌شود + دست POV در دفتر می‌نویسد DAY 3 / URGES.'),
    (p16, 'P16', '1:58', '(no words)', 'میز رؤیای فریم ۲ (چپ، کم‌رنگ) تبدیل می‌شود به همان میز، پررنگ (راست): Dee واقعاً کار می‌کند. رؤیا واقعی شد. هیولا تا زانو.'),
    (p17, 'P17', '2:08', 'SHADOW: "Just one look. Then we work."', 'نور صورتی گوشی از زیر درِ اتاق دیگر بیرون می‌زند. هیولا از دم در در ۲ ثانیه بزرگ می‌شود و دستش را به سمت Dee دراز می‌کند.'),
    (p18, 'P18', '2:18', '(no words)', 'Dee دستش به سمت در می‌رود، می‌ایستد، برمی‌گردد و در دفتر یک خط وسوسه‌ی دیگر می‌کشد. هیولا دوباره کوچک می‌شود.'),
    (p19, 'P19', '2:26', 'SHADOW: "Three out of ten. Was it worth it?"', 'دفتر: 120 MIN. هیولای کوچک گوشه‌ی کاغذ. Dee جواب نمی‌دهد، دور 120 خط می‌کشد.'),
    (p20, 'P20', '2:40', '(no words)', 'صفحه‌ی خالی DAY 2 را پر می‌کند: written a day late (صداقت، نه کمال).'),
    (p21, 'P21', '2:50', '(no words)', 'روز، Dee خوشحال گوشی را از اتاق دیگر برمی‌دارد. میز آفتابی رؤیا حالا واقعی است. یک نخ کوچک را لوله می‌کند و در جیبش می‌گذارد: دعوا واقعی بود، برای بعد.'),
    (p22, 'P22', '3:02', 'SHADOW: "Tomorrow... we can\'t work like this."\nDEE: "We just did."', 'شب. هیولا اندازه‌ی گربه پایین تخت، خواب‌آلود. Dee جمله‌ی خودش را برمی‌گرداند و چراغ را خاموش می‌کند.'),
    (p23, 'P23', '3:14', '(card, no voice)', 'کارت سیاه آخر: سؤال برای بیننده (همان سؤال کامنت).'),
    (p24, 'P24', '3:20', '(no words)', 'اند اسکرین ۱۵ ثانیه با لوگوی جدید + دو ویدیوی بعدی. صدای زنگ نرم.'),
]

# ---------------- boards ----------------
FA = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def fa(s, size): return ImageFont.truetype(FA, size, layout_engine=ImageFont.Layout.RAQM)

def wrap_fa(d, s, f, maxw):
    out, cur = [], ''
    for w_ in s.split(' '):
        tr = (cur + ' ' + w_).strip()
        if d.textlength(tr, font=f, direction='rtl') > maxw and cur: out.append(cur); cur = w_
        else: cur = tr
    out.append(cur); return out

def board(cells, path):
    BW, PW, PAD = 1240, 1160, 40; ph = PW * H // W
    fe, fh, ff = ImageFont.truetype(FONT % 'Bold', 40), ImageFont.truetype(FONT % 'Bold', 34), fa('', 31)
    blocks = []
    for img, tag, tm, line, note in cells:
        im = Image.fromarray(cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)).resize((PW, ph), Image.LANCZOS)
        tmp = ImageDraw.Draw(Image.new('RGB', (10, 10)))
        el = []
        for para in line.split('\n'):
            cur = ''
            for w_ in para.split(' '):
                tr = (cur + ' ' + w_).strip()
                if tmp.textlength(tr, font=fe) > PW - 20 and cur: el.append(cur); cur = w_
                else: cur = tr
            el.append(cur)
        nl = wrap_fa(tmp, note, ff, PW - 20)
        blocks.append((im, tag, tm, el, nl, 60 + ph + 20 + len(el) * 52 + 10 + len(nl) * 46 + 50))
    Ht = PAD + sum(b[5] for b in blocks)
    bd = Image.new('RGB', (BW, Ht), (246, 244, 238)); d = ImageDraw.Draw(bd); y = PAD
    for im, tag, tm, el, nl, bh in blocks:
        d.text((PAD, y), f'{tag}', font=fh, fill=(200, 40, 40)); d.text((PAD + 110, y), tm, font=fh, fill=(90, 90, 96)); y += 54
        bd.paste(im, (PAD, y)); d.rectangle((PAD, y, PAD + PW, y + ph), outline=(30, 30, 30), width=2); y += ph + 18
        for l in el: d.text((PAD + 6, y), l, font=fe, fill=(20, 20, 24) if l != '(no words)' else (140, 140, 146)); y += 52
        y += 8
        for l in nl: d.text((PAD + PW - 6, y), l, font=ff, fill=(70, 70, 80), anchor='ra', direction='rtl'); y += 46
        y += 30; d.line((PAD, y - 14, PAD + PW, y - 14), fill=(210, 206, 196), width=2)
    bd.save(path, quality=88)

if __name__ == '__main__':
    out = sys.argv[2]; os.makedirs(out, exist_ok=True); sm = None
    only = sys.argv[3].split(',') if len(sys.argv) > 3 else None
    cells = []
    for fn, tag, tm, line, note in BEATS:
        if only and tag not in only: continue
        img = fn(sm); cv2.imwrite(os.path.join(out, f'{tag}.jpg'), np.clip(img, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 85])
        cells.append((img, tag, tm, line, note)); print(tag, flush=True)
    for i in range(0, len(cells), 4):
        board(cells[i:i + 4], os.path.join(out, f'board_{i // 4 + 1}.jpg'))
