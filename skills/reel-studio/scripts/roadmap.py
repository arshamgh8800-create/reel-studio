"""59-day content roadmap (10 Dec 2026 - 6 Feb 2027): data + generator for skills/library/topics/roadmap.md and
media/plans/roadmap/roadmap.html (collapsible tree). Edit the data here, then: python3 roadmap.py"""
import datetime as dt, html, os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')
START, DAYS = dt.date(2026, 12, 10), 59

SERIES = {  # weekday -> (key, name, colour, format)
    0: ('race', 'MINDSET RACE', '#FF9500', 'race / challenge, the 4 minds'),
    1: ('lab', 'BRAIN LAB', '#5082FF', 'psychology explainer + real study'),
    2: ('vs', 'VERSUS', '#34C759', 'split screen, Mo vs Dee'),
    3: ('lu', 'LU FILES', '#9668FF', 'lust / cheap dopamine'),
    4: ('rules', 'RULES', '#FFD60A', 'saveable list / protocol'),
    5: ('fable', 'FABLE', '#E8483C', 'one image = one law of life'),
    6: ('exp', 'EXPERIMENT', '#7FD4FF', '"N days of X", day by day'),
}
TOPICS = {
    'race': ["EP 3 The Bar: who hangs on longest (+ Rage)", "EP 4 The Escape Room: who gets out first",
             "EP 5 Born Rich: he starts at the finish line", "EP 6 The Mountain: who reaches the top",
             "EP 7 The Last One Awake (sleep vs scroll)", "EP 8 The 365-Day Rope", "EP 9 Who Finishes the Book",
             "EP 10 The Comeback Race"],
    'lab': ["Why your brain quits on day 3", "Cheap dopamine vs earned dopamine", "The 47-second attention span",
            "The 2 things that erase your goals (sleep + comfort)", "Why you crave junk after a bad day",
            "The 20-second rule (friction)", "Why unfinished tasks haunt you (Zeigarnik)", "The 66-day myth and truth"],
    'vs': ["Perfectionist vs Action Taker", "\"I have to win\" vs \"I need to win\"",
           "Busy vs Productive", "Same 2 boys, 2 habit sets: 2027 vs 2032", "Talent vs Dee", "Planner vs Starter",
           "Tired-day Mo vs tired-day Dee", "Phone on the desk vs phone in the kitchen"],
    'lu': ["Lu's 3 tricks (variable reward)", "Why 2 AM scrolling feels good", "Day 1 of quitting porn: your brain",
           "Why streaks break on day 7", "Lu lives in your bed (phone at night)", "Lu works for a company",
           "Lu vs boredom: who wins", "How Dee beats Lu without willpower"],
    'rules': ["My 12 daily rules (day 59 checklist)", "How to lock in: a 5-step protocol",
              "5 things to delete before 2027", "For the next 90 days, disappear", "Stop adding habits, remove 3",
              "Dee's room: the night-before checklist", "The 3-rule morning", "Winter Arc: the last 30 days"],
    'fable': ["The farmer who checked the seed every hour",
              "Do you need motivation to brush your teeth?", "The curse of discipline: every day looks the same",
              "The boy who saved one brick a day", "The candle and the lighter", "The man who left on January 8", "The bridge built one plank a night",
              "The river and the rock"],
    'exp': ["Become unrecognizable by 2027 (identity shift)",
            "20 push-ups every day: day 1 to day 180", "No sugar for 14 days", "Phone in the kitchen for 30 nights",
            "Fix your whole life in 1 night", "1 hour without a screen after waking, 21 days", "Cold walk instead of the phone"],
}
OVERRIDE = {  # date -> (series key, title, status, note)   (user 10 Dec: videos 1-8 all POSTED)
    dt.date(2026, 12, 10): ('lab', "Video 8: The 4 types who never finish (psychology)", 'done', 'posted 10 Dec'),
    dt.date(2026, 12, 11): ('vs', "Video 9: Day 8 vs Day 48 + Video 10: Two wolves", 'done', 'YT 01:46 + 18:27 (real, from the channel)'),
    dt.date(2026, 12, 12): ('exp', "Video 11: The wall", 'done', 'IG 12 Dec, YT 13 Dec 04:00'),
    dt.date(2026, 12, 13): ('lab', "Video 13: Why your brain quits on day 3", 'sched', 'he posts Sun 13 Dec 03:00'),
    dt.date(2026, 12, 14): ('ask', "Video 12: How to stop overthinking (answer to a comment, real clips)", 'sched', 'Instagram scheduled Mon 14 Dec 03:00'),
}
EXTRA = {'ask': ('ask', 'YOU ASKED', '#FFFFFF', 'video answer to a viewer comment (one-off slot)')}
DONE_POSTED = ["Video 1: The Winter Arc (IG only)", "Video 2: Locked In (IG only)", "Video 3: Motivation vs Discipline vs Obsession (IG only)", "Video 4: 7 Days in Monk Mode (IG only)", "Video 5: MINDSET RACE EP 1 The Treasure (YT 08 Dec 20:24)", "Video 6: MINDSET RACE EP 2 The Fall (YT 09 Dec 14:09)", "Video 7: Your 2027 Resolution Is Already Dead (YT 09 Dec 19:02)", "Video 8: The 4 types who never finish (YT 10 Dec 13:57)", "Video 9: Day 8 vs Day 48 (YT 11 Dec 01:46)", "Video 10: Two wolves (YT 11 Dec 18:27)", "Video 11: The wall (IG 12 Dec, YT 13 Dec 04:00)"]
LONG = [  # 66-DAY SERIES (user 12 Dec: ALL longs = the 66-day episodes, plan skills/library/longs/66-days/plan.md).
    # Title = his real days; the old L-topic in [] = the CLOSEST angle, used only if his log fits it (real story wins).
    (dt.date(2026, 12, 13), 'EP0 Day 0 of 66: How not to be a monkey (origin)', 'next', ['shock fact', 'cast story', "'you' moment", 'the system']),
    (dt.date(2026, 12, 17), "EP1 Days 1-3: the first 90 minutes [L2 Why you can't stop scrolling]", 'plan', ['shock fact', 'cast story', "'you' moment", 'the system']),
    (dt.date(2026, 12, 20), 'EP2 Days 4-6: novelty is gone [L1 What 7 days of monk mode does to your brain]', 'plan', ['shock fact', 'cast story', "'you' moment", 'the system']),
    (dt.date(2026, 12, 24), 'EP3 Days 7-10: week-1 numbers [L5 Cheap vs earned dopamine]', 'plan', ['shock fact', 'cast story', "'you' moment", 'the system']),
    (dt.date(2026, 12, 27), 'EP4 Days 11-13: the dip [L8 Make your brain crave hard things]', 'plan', ['shock fact', 'cast story', "'you' moment", 'the system']),
    (dt.date(2026, 12, 31), "EP5 Days 14-17: resolutions vs a 66-day test [L4 Why you'll quit on January 8]", 'plan', ['shock fact', 'cast story', "'you' moment", 'the system']),
    (dt.date(2027, 1, 3), 'EP6 Days 18-20: environment [L9 Stop adding habits, remove one]', 'plan', ['shock fact', 'cast story', "'you' moment", 'the system']),
    (dt.date(2027, 1, 7), 'EP7 Days 21-24: the 21-day myth [L12 How to lock in for 90 days]', 'plan', ['shock fact', 'cast story', "'you' moment", 'the system']),
    (dt.date(2027, 1, 10), 'EP8 Days 25-27: boredom [L13 Boredom is a superpower]', 'plan', ['shock fact', 'cast story', "'you' moment", 'the system']),
    (dt.date(2027, 1, 14), 'EP9 Days 28-31: first real channel results', 'plan', ['shock fact', 'cast story', "'you' moment", 'the system']),
    (dt.date(2027, 1, 17), 'EP10 Days 32-34: the missed day', 'plan', ['shock fact', 'cast story', "'you' moment", 'the system']),
    (dt.date(2027, 1, 21), 'EP11 Days 35-38: identity [L3 Become unrecognizable: the identity shift]', 'plan', ['shock fact', 'cast story', "'you' moment", 'the system']),
    (dt.date(2027, 1, 24), 'EP12 Days 39-41: perfectionism comes back', 'plan', ['shock fact', 'cast story', "'you' moment", 'the system']),
    (dt.date(2027, 1, 28), 'EP13 Days 42-45: the plateau [L11 The curse of discipline: every day looks the same]', 'plan', ['shock fact', 'cast story', "'you' moment", 'the system']),
    (dt.date(2027, 1, 31), 'EP14 Days 46-48: discipline under pressure', 'plan', ['shock fact', 'cast story', "'you' moment", 'the system']),
    (dt.date(2027, 2, 4), 'EP15 Days 49-52: energy and sleep [L10 Sleep and comfort erase your goals]', 'plan', ['shock fact', 'cast story', "'you' moment", 'the system']),
]
# Istanbul times (UTC+3; US Eastern = Istanbul - 8 h until 14 Mar 2027, then - 7 h)
T_REEL, T_CUT, T_CUT2 = '03:00', '16:00', '21:00'
T_LONG = {6: '18:00', 3: '22:00'}
# user 12 Dec: from Tue 15 Dec the reels follow the LIST order (next item each day), not a fixed weekday
LIST_FROM = dt.date(2026, 12, 15)
ORDER = ['race', 'lab', 'vs', 'lu', 'rules', 'fable', 'exp']  # Sun 10 AM ET, Thu 2 PM ET
ICON = {'done': '✅', 'sched': '⏰', 'next': '▶', 'plan': '○'}
# real publish log (checked on the channel 13 Dec). (number, title, where/when)
POSTED = [(1, 'The Winter Arc', 'IG only'), (2, 'Locked In: Your Next 6 Months', 'IG only'),
          (3, 'Motivation vs Discipline vs Obsession', 'IG only'), (4, '7 Days in Monk Mode', 'IG only'),
          (5, 'MINDSET RACE EP 1 The Treasure', 'YT Tue 08 Dec 20:24'), (6, 'MINDSET RACE EP 2 The Fall', 'YT Wed 09 Dec 14:09'),
          (7, 'Your 2027 Resolution Is Already Dead', 'YT Wed 09 Dec 19:02'), (8, 'The 4 types who never finish', 'YT Thu 10 Dec 13:57'),
          (9, 'Day 8 vs Day 48', 'YT Fri 11 Dec 01:46'), (10, 'Two wolves', 'YT Fri 11 Dec 18:27'),
          (11, 'The wall', 'IG Sat 12 Dec, YT Sun 13 Dec 04:00')]
READY_DAYS = 2   # user 13 Dec: every video ready 2 days before its publish date, so he schedules it (auto-publish)

def build():
    days, used = [], {k: 0 for k in TOPICS}
    long_by_day = {d: l for d, *l in LONG}
    cuts = {}
    for d, t, s, cl in LONG:
        for i, c in enumerate(cl):
            day = d + dt.timedelta(days=i + 1)
            cuts.setdefault(day, []).append((i, f"{t.split()[0]} cut {i + 1}: {c}"))
    for day, lst in cuts.items():  # a fresh long's cut 1 gets the 16:00 slot, an older cut moves to 21:00
        cuts[day] = [(T_CUT if n == 0 else T_CUT2, c) for n, (_, c) in enumerate(sorted(lst, key=lambda x: x[0] != 0))]
    for i in range(DAYS):
        d = START + dt.timedelta(days=i)
        if d in OVERRIDE:
            k, title, st, note = OVERRIDE[d]
            if title in TOPICS.get(k, []): TOPICS[k].remove(title)
            if title.startswith('Video 13: '): used[k] += 1   # the roadmap topic of that slot is made
        else:
            k = ORDER[(ORDER.index('vs') + (d - LIST_FROM).days) % 7] if d >= LIST_FROM else SERIES[d.weekday()][0]; title = TOPICS[k][used[k]] if used[k] < len(TOPICS[k]) else 'NEW TOPIC (pick from ideas.md / trends)'; used[k] += 1; st, note = 'plan', ''
        days.append(dict(date=d, key=k, title=title, status=st, note=note, long=long_by_day.get(d), cut=cuts.get(d)))
    for a, b in zip(days, days[1:]):
        assert a['key'] != b['key'], f"same series twice in a row: {a['date']} {b['date']}"
    return days

def name(k): return next(v[1] for v in list(SERIES.values()) + list(EXTRA.values()) if v[0] == k)
def colour(k): return next(v[2] for v in list(SERIES.values()) + list(EXTRA.values()) if v[0] == k)

def md(days):
    out = ["# 59-day roadmap (10 Dec 2026 - 6 Feb 2027)", "Generated by `scripts/roadmap.py` (edit the data there).",
           "Istanbul times. New reel every day 03:00 (scheduled; = 7 PM New York). LONG Sun 18:00 + Thu 22:00.",
           "4 Short cuts after every long at 16:00 (= 8 AM New York; a 2nd one that day at 21:00). ✅ done  ▶ next  ○ planned", "", "## Tree", "```",
           "Voidmind_SRD", "├── DONE (posted)"]
    full = ["## FULL LIST (every video, numbered: posted + scheduled + planned)",
            f"Rule (user 13 Dec): a video is READY {READY_DAYS} days before its publish date (he uploads + schedules it). "
            "Build only on his order; Claude reminds him on the ready-by date.", "",
            "| # | video | series | publish (Istanbul) | ready by | status |", "|---|---|---|---|---|---|"]
    for num, t, w in POSTED: full.append(f"| {num} | {t} | | {w} | | ✅ posted |")
    num = POSTED[-1][0]
    for x in days:
        if x['status'] == 'done': continue
        if x['title'].startswith('Video '):
            vn = int(x['title'].split(':')[0].split()[1]); t = x['title'].split(': ', 1)[1]
        else:
            num = max(num, 13) + 1; vn = num; t = x['title']
        st = {'sched': '⏰ made, scheduled', 'plan': '○ not made', 'next': '▶ next'}[x['status']]
        rd = x['date'] - dt.timedelta(days=READY_DAYS)
        full.append(f"| {vn} | {t} | {name(x['key'])} | {x['date']:%a %d %b} {T_REEL} | {'' if x['status']=='sched' else f'{rd:%a %d %b}'} | {st} |")
    full += ["", "### Long videos (66-day series)", "| episode | publish | ready by |", "|---|---|---|"]
    for d, t, s_, cl in LONG:
        full.append(f"| {t} | {d:%a %d %b} {T_LONG[d.weekday()]} | {d - dt.timedelta(days=READY_DAYS):%a %d %b} |")
    out = out[:5] + full + [""] + out[5:]
    for x in DONE_POSTED: out.append(f"│   ├── ✅ {x}")
    out.append("├── LONG YOUTUBE = 66-DAY SERIES (16:9, 6-8 min)")
    for d, t, s, cl in LONG:
        out.append(f"│   ├── {ICON[s]} {d:%d %b} {t}")
        for c in cl: out.append(f"│   │   └── cut: {c}")
    keys = [v[0] for v in SERIES.values()]
    for j, k in enumerate(keys):
        last = j == len(keys) - 1
        out.append(f"{'└' if last else '├'}── {name(k)} ({next(v[3] for v in SERIES.values() if v[0] == k)})")
        for x in [x for x in days if x['key'] == k]:
            out.append(f"{' ' if last else '│'}   ├── {ICON[x['status']]} {x['date']:%d %b} {x['title']}" + (f"  [{x['note']}]" if x['note'] else ''))
    out += ["```", "", "## Calendar", "| Date | New reel 03:00 | Long / cuts |", "|---|---|---|"]
    for x in days:
        b = " · ".join(([f"**LONG {T_LONG[x['date'].weekday()]}:** {x['long'][0]}"] if x['long'] else []) + [f"{tm} {c}" for tm, c in (x['cut'] or [])])
        out.append(f"| {x['date']:%a %d %b} | {ICON[x['status']]} {name(x['key'])}: {x['title']} | {b} |")
    return "\n".join(out) + "\n"

def page(days):
    e = html.escape
    li = lambda s, t, extra='': f'<li class="{s}"><span class="i">{ICON[s]}</span>{t}{extra}</li>'
    tree = [f'<details open><summary><b>DONE · posted</b> <em>{len(DONE_POSTED)}</em></summary><ul>'] + [li('done', e(x)) for x in DONE_POSTED] + ['</ul></details>']
    tree.append(f'<details open><summary><span class="dot" style="background:#fff"></span><b>LONG YOUTUBE</b> <em>{len(LONG)}</em></summary><ul>')
    for d, t, s, cl in LONG:
        tree.append(li(s, f'<b>{d:%a %d %b} {T_LONG[d.weekday()]}</b> {e(t)}', '<ul class="cuts">' + ''.join(f'<li>↳ {(d + dt.timedelta(days=i + 1)):%a} · Short {i + 1}: {e(c)}</li>' for i, c in enumerate(cl)) + '</ul>'))
    tree.append('</ul></details>')
    for v in SERIES.values():
        k = v[0]; items = [x for x in days if x['key'] == k]
        tree.append(f'<details><summary><span class="dot" style="background:{v[2]}"></span><b>{v[1]}</b> <small>{e(v[3])}</small> <em>{len(items)}</em></summary><ul>')
        for x in items:
            tree.append(li(x['status'], f'<b>{x["date"]:%d %b}</b> {e(x["title"])}' + (f' <small class="n">{e(x["note"])}</small>' if x['note'] else '')))
        tree.append('</ul></details>')
    cal = []
    for x in days:
        b = (f'<span class="lg">{T_LONG[x["date"].weekday()]} LONG · {e(x["long"][0])}</span><br>' if x['long'] else '') + ''.join(f'<span class="ct">{tm} · {e(c)}</span><br>' for tm, c in (x['cut'] or []))
        cal.append(f'<tr class="{x["status"]}"><td>{x["date"]:%a %d %b}</td><td><span class="dot" style="background:{colour(x["key"])}"></span>'
                   f'{ICON[x["status"]]} <small>{name(x["key"])}</small><br>{e(x["title"])}</td><td>{b}</td></tr>')
    n_done = sum(x['status'] == 'done' for x in days) + len(DONE_POSTED)
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Voidmind_SRD - 59-day roadmap</title><style>
body{{margin:0;background:#0d0d10;color:#fafafa;font:15px/1.45 Inter,system-ui,sans-serif;
background-image:linear-gradient(#ffffff08 1px,transparent 1px),linear-gradient(90deg,#ffffff08 1px,transparent 1px);background-size:32px 32px}}
main{{max-width:880px;margin:auto;padding:24px 16px 60px}} h1{{font-size:26px;margin:0}} h2{{font-size:18px;margin:32px 0 10px;color:#9a9aa2}}
.sub{{color:#9a9aa2;margin:6px 0 18px}} .kpi{{display:flex;gap:10px;flex-wrap:wrap}} .kpi div{{background:#18191e;border:1px solid #2c2d34;border-radius:14px;padding:10px 14px}}
.kpi b{{font-size:22px;display:block}} details{{background:#18191e;border:1px solid #2c2d34;border-radius:16px;margin:10px 0;padding:6px 14px}}
summary{{cursor:pointer;padding:6px 0;list-style:none}} summary em{{float:right;font-style:normal;color:#9a9aa2}} summary small{{color:#9a9aa2;margin-left:6px}}
ul{{list-style:none;margin:4px 0 8px;padding-left:22px;border-left:2px solid #2c2d34}} li{{padding:3px 0}} .i{{display:inline-block;width:22px}}
li.done{{color:#9a9aa2}} li.next{{color:#fff;font-weight:600}} .cuts{{border:0;padding-left:26px;color:#9a9aa2;font-size:13px}} .n{{color:#FFD60A}}
.dot{{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:8px}}
table{{width:100%;border-collapse:collapse;background:#18191e;border-radius:16px;overflow:hidden}} td{{padding:8px 10px;border-top:1px solid #2c2d34;vertical-align:top}}
td:first-child{{white-space:nowrap;color:#9a9aa2;width:96px}} td small{{color:#9a9aa2}} tr.next td{{background:#5082ff22}} tr.done td{{opacity:.6}}
.lg{{background:#5082FF;color:#fff;border-radius:8px;padding:2px 8px;font-weight:600}} .ct{{color:#9a9aa2;font-size:13px}}
</style></head><body><main>
<h1>Voidmind_SRD · 59-day roadmap</h1><div class="sub">10 Dec 2026 → 6 Feb 2027 · Istanbul times · new reel daily 03:00 (scheduled) · LONG Sun 18:00 + Thu 22:00 · 4 Short cuts after each long at 16:00 · ✅ done ▶ next ○ planned</div>
<div class="kpi"><div><b>{n_done}</b>done</div><div><b>{DAYS}</b>daily reels</div><div><b>{len(LONG)}</b>long videos</div><div><b>{4 * len(LONG)}</b>Short cuts</div><div><b>7</b>series</div></div>
<h2>Publish times (Istanbul → New York)</h2><table><tr><td>LONG</td><td>Sun 18:00 → 10 AM · Thu 22:00 → 2 PM</td><td></td></tr><tr><td>Short cuts</td><td>16:00 → 8 AM (2nd cut same day 21:00 → 1 PM)</td><td></td></tr><tr><td>New reel</td><td>03:00 (scheduled) → 7 PM prime time</td><td></td></tr></table><h2>Tree (tap a branch)</h2>{''.join(tree)}
<h2>Calendar</h2><table>{''.join(cal)}</table></main></body></html>"""

if __name__ == '__main__':
    days = build()
    open(os.path.join(ROOT, 'skills/library/topics/roadmap.md'), 'w').write(md(days))
    os.makedirs(os.path.join(ROOT, 'media/plans/roadmap'), exist_ok=True)
    open(os.path.join(ROOT, 'media/plans/roadmap/roadmap.html'), 'w').write(page(days))
    print(len(days), 'days', {k: sum(x['key'] == k for x in days) for k in TOPICS})
