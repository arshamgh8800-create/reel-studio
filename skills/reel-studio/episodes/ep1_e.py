"""EP1 "Days 2-3" in STYLE E (script v3, approved 16 Dec: few words, the shadow tempts in 1-2 sentences, his real clips).
Render: python3 ../scripts/style_e.py ep1_e.py WORK   (WORK = studio work dir with sm/ clips + vo/ lines)
Every shot = (start, end, draw(t, u, d, clips)) ; u = time inside the shot, d = shot length.
"""
import math, os, sys
import numpy as np, cv2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from style_e import *

REAL3 = 'REAL · DAY 3'
def zoom(u, d, a=1.0, b=1.04): return a + (b - a) * min(1, u / max(d, 0.1))

# ---------------- COLD OPEN ----------------
def s_open(t, u, d, c):                       # 0-12: bed, phone dark, red scribble, the shadow rises and speaks
    fr = bg_of('bed').copy(); clock(fr, 1650, 230, 44, 8, 10)
    k = seg(u, 0.0, 3.0)
    shadow(fr, t, 640 - 40 * k, 790, 0.25 + 0.8 * k, eyes=seg(u, 0.4, 0.8), src=(840, 520), rise=k)
    dee(fr, t, 'bedphone', 'sleep' if abs(u - 3.2) < 0.08 or abs(u - 9.0) < 0.08 else 'sad:d', 840, FLOOR, light=None)
    rng = np.random.default_rng(int(t * 8))                      # red scribble = the fight (no words, no person)
    pts = np.array([[880 + 70 * math.cos(a) + rng.normal(0, 8), 250 + 32 * math.sin(a * 1.3) + rng.normal(0, 6)] for a in np.linspace(0, 14, 50)], np.int32)
    cv2.polylines(fr, [pts], False, (40, 40, 200), 4, cv2.LINE_AA)
    return finish(fr, t, zoom(u, d, 1.0, 1.06), 3)

def s_title(t, u, d, c):                      # 12-16: he looks at the clock, stands up; DAY 3 / 66
    fr = bg_of('bed').copy(); clock(fr, 1650, 230, 44, 8, 10 + u * 2)
    up = seg(u, 0.8, 1.4)
    shadow(fr, t, 600, 790, 1.05, eyes=1 - 0.6 * seg(u, 1.4, 1.8))
    if up < 0.5: dee(fr, t, 'bedphone', 'determined:u', 840, FLOOR)
    else: dee(fr, t, 'idle', 'determined', 880, FLOOR + 10)
    fr = finish(fr, t, zoom(u, d, 1.06, 1.1), None)
    k = seg(u, 1.6, 2.0); text(fr, 'DAY 3 / 66', 1420, H / 2 - 60, 96, k, weight='ExtraBold')
    return fr

# ---------------- THE RULE ----------------
def win(clip, label, room='desk', day=3, w=1180, zoomr=(1.0, 1.03)):
    def f(t, u, d, c):
        fr = bg_of(room).copy(); fr *= 0.55
        glass(fr, c.frame(clip, u), label, W / 2, H / 2 + 10, w, seg(u, 0, 0.25), push=1 + 0.05 * u / d)
        return finish(fr, t, zoom(u, d, *zoomr), day)
    return f

def s_chapter(title, sub, room='dark', day=None):
    def f(t, u, d, c):
        fr = bg_of(room).copy(); fr = finish(fr, t, zoom(u, d), day); chapter(fr, t, 0.0 + t - u, title, sub); return fr
    return f

RULES = ['66 DAYS', '90 MIN A DAY', 'PHONE IN ANOTHER ROOM', '1 LINE ON PAPER PER URGE']
def s_rule(t, u, d, c):                        # rule card, the 4th line lands on Dee's "one line on paper"
    fr = bg_of('desk').copy(); fr *= 0.5
    dee(fr, t, 'idle', 'calm', 360, FLOOR, sc=0.9)
    page(fr, 1180, 520, 860, 560, seg(u, 0, 0.4))
    text(fr, 'THE RULE', 1180, 320, 40, seg(u, 0, 0.4), weight='ExtraBold', col=(40, 40, 60))
    for i, s in enumerate(RULES):
        a0 = 0.5 + 0.6 * i if i < 3 else 4.6
        text(fr, s, 1180, 410 + 92 * i, 44 if i < 3 else 40, seg(u, a0, a0 + 0.35), weight='Bold', col=(40, 40, 60) if i < 3 else (60, 60, 200))
    return finish(fr, t, zoom(u, d), 3)

# ---------------- DAY TWO ----------------
def s_machine(t, u, d, c):                     # Monday: he drags in a new washing machine box, the clock jumps to noon
    fr = bg_of('hall').copy()
    x = 200 + 420 * seg(u, 0, 4.5)
    hh, mm = (9 + 3 * seg(u, 3.0, 5.0)), 0
    clock(fr, 1650, 230, 44, int(hh), (hh % 1) * 60)
    cv2.rectangle(fr, P(x + 120, 600), P(x + 380, FLOOR), (60, 90, 120), -1); cv2.rectangle(fr, P(x + 120, 600), P(x + 380, FLOOR), (30, 40, 50), 4)
    text(fr, 'WASHING MACHINE', x + 250, 690, 24, weight='Bold', col=(30, 40, 50))
    cv2.line(fr, P(x + 140, 640), P(x + 360, 640), (40, 60, 80), 3)
    walk = 'walk' if int(u * 2.5) % 2 == 0 and u < 4.5 else 'walk2' if u < 4.5 else 'idle'
    dee(fr, t, walk, 'tired', x, FLOOR, sc=0.95)
    k = seg(u, 4.2, 5.2); shadow(fr, t, x - 200, FLOOR - 10, 0.55 * k, eyes=k, alpha=k)
    fr = finish(fr, t, zoom(u, d), 2, 'MONDAY')
    if u > 3: text(fr, '12:00', 1650, 320, 34, seg(u, 4.6, 5.0), weight='Bold')
    return fr

def tally(fr, x, y, n, alpha=1.0):
    for i in range(n): cv2.line(fr, P(x + 22 * i, y), P(x + 22 * i + 4, y + 60), (40, 40, 60), 5, cv2.LINE_AA)

def s_block2(t, u, d, c):                      # noon: timer, hand drifts three times -> three lines, FOCUS 3/10
    fr = bg_of('desk').copy()
    left = max(0, 90 * 60 - u * 140); text(fr, f'{int(left // 60)}:{int(left % 60):02d}', 1210, 540, 64, weight='Bold', col=(200, 200, 210))
    reach = any(a < u < a + 0.9 for a in (1.0, 3.2, 5.4)); n = sum(u > a + 0.9 for a in (1.0, 3.2, 5.4))
    dee(fr, t, 'sitreach' if reach else 'sit', 'tired:r' if reach else 'determined:r', 900, FLOOR - 40, sc=0.85)
    page(fr, 1430, 760, 170, 120); tally(fr, 1380, 730, n)
    fr = finish(fr, t, zoom(u, d), 2, 'MONDAY')
    text(fr, f'URGES  {n}', 1660, 360, 34, seg(u, 1.9, 2.2), weight='Bold')
    a = seg(u, 6.8, 7.3); text(fr, 'FOCUS  3 / 10', 1660, 420, 34, a, weight='Bold', col=(150, 150, 235))
    return fr

def s_night2(t, u, d, c):                      # night: page DAY 2 empty, he sleeps; "you forgot to write it down"
    fr = bg_of('bednight').copy(); clock(fr, 1650, 230, 44, 2, 30)
    dee(fr, t, 'bedsit', 'sleep', 820, FLOOR, breathe=True)
    k = seg(u, 1.0, 2.2); shadow(fr, t, 520, 790, 0.9 * k, eyes=k, alpha=k)
    page(fr, 1360, 640, 330, 400, seg(u, 0, 0.5))
    text(fr, 'DAY 2 / 66', 1360, 500, 38, seg(u, 0, 0.5), handw=True, col=(60, 60, 70))
    text(fr, '(empty)', 1360, 660, 30, seg(u, 0.4, 0.8) * 0.5, handw=True, col=(100, 100, 110))
    return finish(fr, t, zoom(u, d), 2, 'MONDAY')

def bookcard(head, body):
    def f(t, u, d, c):
        fr = bg_of('dark').copy()
        k = seg(u, 0, 0.5); page(fr, W / 2, H / 2, 1240, 620, k)
        text(fr, 'FROM THE BOOK PAGE', W / 2, 300, 26, k, weight='Bold', col=(90, 90, 120))
        text(fr, head, W / 2, 380, 52, k, weight='ExtraBold', col=(40, 40, 60))
        text(fr, body, W / 2, 560, 46, seg(u, 0.4, 0.9), weight='SemiBold', col=(50, 50, 66), maxw=1080)
        return finish(fr, t, zoom(u, d, 1.0, 1.03), None)
    return f

def write_page(day_label, lines, note=None, day=2, extra='MONDAY'):
    def f(t, u, d, c):
        fr = bg_of('dark').copy(); page(fr, W / 2, H / 2 + 10, 900, 700)
        text(fr, day_label, W / 2, 250, 46, 1, handw=True, col=(50, 50, 60))
        for i, s in enumerate(lines):
            img = text_img(s, 44, handw=True, col=(60, 50, 50)); paste(fr, img, W / 2, 340 + 70 * i, 1, reveal=seg(u, 0.3 + 0.9 * i, 1.1 + 0.9 * i))
        if note:
            base = 0.3 + 0.9 * len(lines) + 0.4
            for i, s in enumerate(note):
                img = text_img(s, 46, handw=True, col=(60, 60, 200)); paste(fr, img, W / 2, 560 + 74 * i, 1, reveal=seg(u, base + 1.4 * i, base + 1.4 * i + 1.3))
        return finish(fr, t, zoom(u, d, 1.0, 1.04), day, extra)
    return f

# ---------------- DAY THREE ----------------
def s_frozen(t, u, d, c):                      # Tuesday morning: frozen with the phone, WHAT IF bubbles, the hour races
    fr = bg_of('bed').copy()
    race = seg(u, 3.0, 6.0); clock(fr, 1650, 230, 44, 8 + race, (race * 60) % 60 + 5)
    shadow(fr, t, 600, 790, 0.95, eyes=1)
    dee(fr, t, 'bedphone', 'scared:d', 840, FLOOR, light=(85, 445))
    bubbles(fr, t, 860, 430, 6, grow=seg(u, 0, 1.2))
    fr = finish(fr, t, zoom(u, d), 3, 'TUESDAY')
    text(fr, '1 HOUR GONE', 1650, 330, 32, seg(u, 5.2, 5.6), weight='Bold', col=(120, 120, 235))
    return fr

def s_carry(t, u, d, c):                       # he takes the phone to the other room
    fr = bg_of('hall').copy()
    x = 400 + 900 * seg(u, 0, d)
    dee(fr, t, 'phone' if u < 0.6 else ('walk' if int(u * 2.5) % 2 == 0 else 'walk2'), 'determined', x, FLOOR, sc=0.95)
    return finish(fr, t, zoom(u, d), 3, 'TUESDAY')

def s_desk3(t, u, d, c):                       # at the desk: bubbles still there, the shadow leans in, Dee asks
    fr = bg_of('desk').copy()
    shadow(fr, t, 620 + 40 * seg(u, 0, 2), FLOOR - 10, 1.05, eyes=1)
    dee(fr, t, 'sit' if u < 4 else 'sitthink', 'sad:l' if u < 4 else 'think', 940, FLOOR - 40, sc=0.85)
    bubbles(fr, t, 960, 460, 6, grow=1)
    return finish(fr, t, zoom(u, d), 3, 'TUESDAY')

def s_question(t, u, d, c):                    # the question on paper
    fr = bg_of('dark').copy(); page(fr, W / 2, H / 2 + 10, 1100, 520)
    for i, s in enumerate(['DID THIS ACTUALLY HAPPEN...', 'OR IS IT ONLY IN MY HEAD?']):
        img = text_img(s, 64, handw=True, col=(50, 50, 60)); paste(fr, img, W / 2, 470 + 110 * i, 1, reveal=seg(u, 0.3 + 1.6 * i, 1.8 + 1.6 * i))
    return finish(fr, t, zoom(u, d, 1.0, 1.05), 3, 'TUESDAY')

def s_pop(t, u, d, c):                         # "it could happen..." "could. not did." bubbles pop, the shadow shrinks
    fr = bg_of('desk').copy()
    k = seg(u, 4.0, 7.5); shadow(fr, t, 620 - 40 * k, FLOOR - 10 - 0 * k, 1.05 - 0.75 * k, eyes=1 - 0.5 * k)
    dee(fr, t, 'sit', 'determined:l' if u < 4 else 'calm', 940, FLOOR - 40, sc=0.85)
    bubbles(fr, t, 960, 460, 6, grow=1, popped=seg(u, 3.9, 6.6))
    return finish(fr, t, zoom(u, d), 3, 'TUESDAY')

def s_counters(t, u, d, c):                    # block done: 120 MIN · URGES 2 · FOCUS 3/10; the taunt; he circles 120
    fr = bg_of('desk').copy()
    k = seg(u, 1.0, 2.0); shadow(fr, t, 560, FLOOR - 10, 0.35 + 0.35 * k, eyes=1)
    dee(fr, t, 'sit', 'calm' if u < 6 else 'determined', 940, FLOOR - 40, sc=0.85)
    fr = finish(fr, t, zoom(u, d), 3, 'TUESDAY')
    for i, s in enumerate(['120 MIN', 'URGES  2', 'FOCUS  3 / 10']):
        text(fr, s, 1500, 330 + 80 * i, 50, seg(u, 0.2 + 0.4 * i, 0.5 + 0.4 * i), weight='ExtraBold', col=(245, 245, 245) if i < 2 else (150, 150, 235))
    c_ = seg(u, 6.2, 7.4)
    if c_ > 0: cv2.ellipse(fr, (1500, 334), (150, 52), 0, -90, -90 + 360 * c_, (70, 70, 235), 5, cv2.LINE_AA)
    return fr

# ---------------- THE NUMBERS ----------------
BARS = [('CLAUDE', 34, 'WORK ON THIS CHANNEL', (200, 170, 90)), ('TIKTOK', 22, '', (90, 90, 230)), ('INSTAGRAM', 20, '', (160, 90, 220))]
def s_numbers(t, u, d, c):
    fr = bg_of('deskeve').copy(); fr *= 0.5
    glass(fr, c.frame('D03_screen.jpeg', u), REAL3 + ' · SCREEN TIME', 520, H / 2 + 10, 300, seg(u, 0, 0.3))
    text(fr, 'TOTAL  2 H', 1240, 250, 54, seg(u, 0.4, 0.8), weight='ExtraBold')
    for i, (n, m, note, col) in enumerate(BARS):
        a0 = 1.0 + 0.7 * i; k = seg(u, a0, a0 + 1.2); y = 380 + 130 * i
        paste(fr, text_img(n, 34, 'Bold'), 880, y, seg(u, a0, a0 + 0.3), anchor='l')
        cv2.rectangle(fr, (1110, y - 22), (1110 + int(16 * m * k), y + 22), col, -1)
        paste(fr, text_img(f'{int(round(m * k))} MIN', 34, 'Bold'), 1130 + int(16 * m * k), y, seg(u, a0, a0 + 0.3), anchor='l')
        if note: paste(fr, text_img('= ' + note, 26, 'SemiBold', (180, 180, 190)), 880, y + 46, seg(u, a0 + 1, a0 + 1.4), anchor='l')
    k = seg(u, 4.0, 4.6)
    if k > 0:
        cv2.rectangle(fr, (870, 760), (1720, 840), (40, 40, 120), -1)
        text(fr, '22 + 20 = 42 MIN SCROLLING', 1295, 800, 44, k, weight='ExtraBold')
    return finish(fr, t, zoom(u, d, 1.0, 1.03), 3, 'TUESDAY')

# ---------------- MY SYSTEM ----------------
def s_system(t, u, d, c):
    fr = bg_of('dark').copy(); page(fr, W / 2, H / 2 + 10, 1180, 640)
    text(fr, 'MY SYSTEM', W / 2, 260, 56, 1, handw=True, col=(50, 50, 60))
    paste(fr, text_img('1. 90 MIN, PHONE IN ANOTHER ROOM', 46, handw=True, col=(60, 50, 50)), W / 2, 380, 1)
    for i, s in enumerate(['2. BEFORE THE BLOCK: ONE QUESTION ON PAPER.', 'LOG RIGHT AFTER.']):
        paste(fr, text_img(s, 46, handw=True, col=(60, 60, 200)), W / 2, 480 + 80 * i, 1, reveal=seg(u, 0.6 + 1.8 * i, 2.3 + 1.8 * i))
    k = seg(u, 5.0, 6.0); shadow(fr, t, 1650, FLOOR, 0.7 * k, eyes=k, alpha=k)
    return finish(fr, t, zoom(u, d, 1.0, 1.04), 3, 'TUESDAY')

def s_tocam(t, u, d, c):                       # Dee to the camera
    fr = bg_of('dark').copy()
    lamp = np.zeros((H, W), np.float32); cv2.circle(lamp, (960, 520), 330, 1, -1); fr += cv2.GaussianBlur(lamp, (0, 0), 120)[..., None] * np.array([40, 46, 52], np.float32)
    dee(fr, t, 'idle', 'calm' if u < 2.5 else 'happy', 960, FLOOR + 160, sc=1.25)
    return finish(fr, t, zoom(u, d, 1.0, 1.05), 3, 'TUESDAY')

# ---------------- END ----------------
def s_ring(t, u, d, c):
    fr = bg_of('desk').copy()
    text(fr, '00:00', 1210, 540, 70, 1, weight='Bold', col=(120, 120, 235) if int(u * 4) % 2 else (230, 230, 240))
    dee(fr, t, 'sit', 'happy', 940, FLOOR - 40, sc=0.85)
    return finish(fr, t, zoom(u, d), 3, 'TUESDAY')

def s_final(t, u, d, c):                       # pink phone back in his hand; last lines; the shadow dissolves; comment question
    fr = bg_of('hall').copy()
    dis = seg(u, 9.6, 12.0)
    shadow(fr, t, 640, FLOOR - 10, 0.95 * (1 - dis), eyes=1 - dis, alpha=1 - dis)
    dee(fr, t, 'phone', 'calm' if u < 8.6 else 'determined', 1180, FLOOR, light=(55, 330))
    fr = finish(fr, t, zoom(u, d, 1.0, 1.05), 3, 'TUESDAY')
    k = seg(u, 12.2, 12.8)
    text(fr, 'WHAT PULLED YOU AWAY TODAY:', 600, 430, 46, k, weight='ExtraBold')
    text(fr, 'YOUR PHONE OR YOUR HEAD?', 600, 500, 40, k, weight='Bold', col=(150, 150, 235)); text(fr, 'ONE WORD BELOW.', 600, 560, 36, k, weight='Bold', col=(150, 150, 235))
    return fr

LOGO = None
def s_hold(t, u, d, c):                        # end screen: empty page + channel logo centred (rule 5.6)
    global LOGO
    if LOGO is None:
        from PIL import Image
        im = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'profile.png')).convert('RGBA').resize((300, 300))
        a = np.asarray(im).astype(np.float32); LOGO = np.dstack([a[..., 2::-1], a[..., 3:4] / 255])
    fr = bg_of('dark').copy() * 0.8
    paste(fr, LOGO, W / 2, H / 2, seg(u, 0, 0.6))
    return finish(fr, t, 1.0 + 0.02 * u / d, None, beat=False)

SHOTS = [
    (0.0, 12.0, s_open), (12.0, 16.0, s_title),
    (16.0, 17.8, s_chapter('THE RULE', '66 days. One block a day.')),
    (17.8, 22.8, win('away', REAL3 + ' · PHONE LEAVES')), (22.8, 27.8, win('timer', REAL3 + ' · TIMER')),
    (27.8, 32.8, win('paper', REAL3 + ' · THE PAGE')), (32.8, 40.4, s_rule),
    (40.4, 42.2, s_chapter('MONDAY', 'Day 2 / 66', day=None)),
    (42.2, 51.4, s_machine), (51.4, 60.0, s_block2), (60.0, 67.0, s_night2),
    (67.0, 77.4, bookcard('Lally et al., 2009', '96 people built a habit for 12 weeks. Missing one day did not really change how the habit formed.')),
    (77.4, 86.0, write_page('DAY 2 / 66 - 14 DEC', ['90 MIN - CONTENT ONLY - DONE', 'WRITTEN A DAY LATE'], ['GETTING DISTRACTED IS NOT THE PROBLEM.', 'HOW FAST YOU COME BACK IS.'])),
    (86.0, 87.8, s_chapter('TUESDAY', 'Day 3 / 66')),
    (87.8, 95.0, s_frozen), (95.0, 97.4, s_carry), (97.4, 105.4, win('phone_alone', REAL3 + ' · THE OTHER ROOM', room='hall')),
    (105.4, 114.0, s_desk3),
    (114.0, 123.4, bookcard('LaFreniere & Newman, 2020', '29 people with anxiety logged their worries for 10 days, then checked them. About 91% never came true.')),
    (123.4, 131.0, s_question), (131.0, 140.0, s_pop),
    (140.0, 146.0, win('work', REAL3 + ' · THE BLOCK')), (146.0, 150.4, win('spot', REAL3 + ' · THE EMPTY SPOT')),
    (150.4, 157.6, win('urge', REAL3 + ' · ONE URGE, ONE LINE')), (157.6, 163.0, win('tally', REAL3 + ' · TWO LINES')),
    (163.0, 168.0, win('end', REAL3 + ' · DONE')), (168.0, 181.0, s_counters),
    (181.0, 182.8, s_chapter('THE NUMBERS', 'Tuesday, the whole day')), (182.8, 201.0, s_numbers),
    (201.0, 202.8, s_chapter('MY SYSTEM', 'Piece two')), (202.8, 215.0, s_system), (215.0, 221.2, s_tocam),
    (221.2, 223.2, s_ring), (223.2, 229.2, win('get1', REAL3 + ' · BLOCK OVER', room='hall')), (229.2, 234.2, win('get2', REAL3 + ' · NOW I GET IT', room='hall')),
    (234.2, 253.0, s_final), (253.0, 268.0, s_hold),
]
TOT = 268.0

VO = [  # (time, line file, words)
    (0.5, 'shadow1', 'Day three. A fight the minute you woke up, and you already lost.'),
    (6.6, 'shadow2', 'Why even try today? Rest. Start again tomorrow.'),
    (36.0, 'dee1', 'Every time my hand goes for the phone, one line on paper.'),
    (47.6, 'shadow3', 'Half the morning is gone. Leave it for tomorrow.'),
    (62.6, 'shadow4', 'You forgot to write it down. Why not quit now?'),
    (72.6, 'dee2', "Missing once doesn't break a habit. So I won't miss twice."),
    (89.0, 'shadow5', 'Play the fight again. Just once more.'),
    (106.2, 'shadow6', "Your phone is in the other room. I'm not."),
    (110.2, 'dee3', 'So what do I do when the distraction is in my head?'),
    (127.4, 'dee4', 'Did it happen? Or is it only in my head?'),
    (131.6, 'shadow7', 'It could happen...'),
    (133.8, 'dee5', 'Could. Not did.'),
    (171.0, 'shadow8', 'Two hours, and your focus is still a three. Why bother?'),
    (189.0, 'shadow9', 'Forty-two minutes. Those were mine.'),
    (194.4, 'dee6', "On day one I couldn't even see that number. Now I can."),
    (208.2, 'shadow10', "Tomorrow I'll be louder. Then what?"),
    (211.4, 'dee7', 'Then I ask you the question again.'),
    (215.8, 'dee8', 'If your head is loud today, write the question. Then start a timer.'),
    (235.4, 'shadow11', 'A fight on day three, and you still came back.'),
    (239.6, 'shadow12', "Sixty-three days left. I'll be here."),
    (243.6, 'dee9', 'So will I.'),
]
SFX = [(0.3, 'buzz'), (1.0, 'boom'), (13.6, 'boom'), (16.0, 'whoosh'), (17.8, 'whoosh'), (22.8, 'whoosh'), (27.8, 'whoosh'),
       (33.3, 'scratch'), (40.4, 'whoosh'), (45.2, 'tick'), (52.4, 'scratch'), (54.6, 'scratch'), (56.8, 'scratch'), (67.2, 'ding'),
       (77.8, 'scratch'), (78.7, 'scratch'), (80.4, 'scratch'), (81.8, 'scratch'), (86.0, 'whoosh'), (90.8, 'tick'), (97.4, 'whoosh'), (99.0, 'buzz'),
       (114.2, 'ding'), (123.8, 'scratch'), (125.4, 'scratch'), (134.9, 'pop'), (135.4, 'pop'), (135.9, 'pop'), (136.4, 'pop'), (136.9, 'pop'), (137.4, 'pop'),
       (140.0, 'whoosh'), (157.6, 'whoosh'), (165.4, 'beep'), (168.2, 'thud'), (174.4, 'scratch'), (181.0, 'whoosh'), (184.0, 'tick'), (186.8, 'thud'),
       (201.0, 'whoosh'), (203.4, 'scratch'), (205.2, 'scratch'), (221.2, 'beep'), (223.2, 'whoosh'), (244.0, 'boom'), (246.6, 'chime'), (253.2, 'chime')]
MUSIC = [(0, 40.4, 0.05, 46.0), (40.4, 86.0, 0.045, 49.0), (86.0, 140.0, 0.055, 41.2), (140.0, 181.0, 0.05, 55.0), (181.0, 234.2, 0.045, 49.0), (234.2, 268.0, 0.05, 55.0)]
QUIET = [(253.0, 268.0)]
# library music cues (rule 3.6, sound library): (start, end, name, level) - levels put music ~2-3 dB under the voice
CUES = [(0.0, 140.0, 'dark_tense_pulse', 0.35), (140.0, 234.2, 'hopeful_felt_piano', 0.62), (234.2, 268.0, 'resolve_piano_strings', 1.6)]
# library SFX levels (files are peak -1 dB): kept under the voice
SFX_GAIN = {'boom': 0.36, 'buzz': 0.24, 'whoosh': 0.28, 'ding': 0.24, 'pop': 0.25, 'scratch': 0.28,
            'tick': 0.3, 'beep': 0.28, 'thud': 0.4, 'chime': 0.38}
