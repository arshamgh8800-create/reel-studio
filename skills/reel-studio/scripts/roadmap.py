"""59-day content roadmap (10 Dec 2026 - 6 Feb 2027): data + generator for references/roadmap.md and
media/roadmap/roadmap.html (collapsible tree). Edit the data here, then: python3 roadmap.py"""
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
    'vs': ["Perfectionist vs Action Taker", "Day 8 vs Day 48", "\"I have to win\" vs \"I need to win\"",
           "Busy vs Productive", "Same 2 boys, 2 habit sets: 2027 vs 2032", "Talent vs Dee", "Planner vs Starter",
           "Loud goals vs Quiet goals"],
    'lu': ["Lu's 3 tricks (variable reward)", "Why 2 AM scrolling feels good", "Day 1 of quitting porn: your brain",
           "Why streaks break on day 7", "Lu lives in your bed (phone at night)", "Lu works for a company",
           "Lu vs boredom: who wins", "How Dee beats Lu without willpower"],
    'rules': ["My 12 daily rules (day 59 checklist)", "How to lock in: a 5-step protocol",
              "5 things to delete before 2027", "For the next 90 days, disappear", "Stop adding habits, remove 3",
              "Dee's room: the night-before checklist", "The 3-rule morning", "Winter Arc: the last 30 days"],
    'fable': ["Two wolves (the version nobody tells)", "The farmer who checked the seed every hour",
              "Do you need motivation to brush your teeth?", "The curse of discipline: every day looks the same",
              "The boy who saved one brick a day", "The candle and the lighter", "The man who left on January 8",
              "The river and the rock"],
    'exp': ["Wall-staring 30 min a day for 7 days", "Become unrecognizable by 2027 (identity shift)",
            "20 push-ups every day: day 1 to day 180", "No sugar for 14 days", "Phone in the kitchen for 30 nights",
            "Fix your whole life in 1 night", "1 hour without a screen after waking, 21 days", "Cold walk instead of the phone"],
}
OVERRIDE = {  # date -> (series key, title, status, note)
    dt.date(2026, 12, 10): ('lab', "Video 8: The 4 types who never finish (psychology)", 'done', 'publish today 21:00, user 10 Dec'),
    dt.date(2026, 12, 11): ('race', "Video 5: MINDSET RACE EP 1 The Treasure", 'done', 'publish'),
    dt.date(2026, 12, 12): ('exp', "Video 4: 7 Days in Monk Mode", 'done', 'publish'),
    dt.date(2026, 12, 13): ('race', "Video 6: MINDSET RACE EP 2 The Fall", 'done', 'publish'),
    dt.date(2026, 12, 14): ('vs', "Video 7: Your 2027 Resolution Is Already Dead", 'done', 'publish'),
    dt.date(2026, 12, 15): ('lab', "Video 3: Motivation vs Discipline vs Obsession", 'done', 'publish'),
    dt.date(2026, 12, 31): ('lu', "New Year's Eve: Lu's biggest night (the quiet advantage)", 'plan', 'timely: New Year\'s Eve'),
    dt.date(2027, 1, 1): ('rules', "365 Days. 365 Chances: one X a day", 'plan', 'timely: 1 Jan'),
    dt.date(2027, 1, 8): ('race', "Quitter's Day: why you quit TODAY", 'plan', 'timely: Quitter\'s Day (2nd Friday)'),
}
DONE_POSTED = ["Video 1: The Winter Arc: 24 Days Left (posted)", "Video 2: Locked In: Your Next 6 Months (posted)"]
LONG = [  # (date, title, status, cuts in publish order: 1 shock fact, 2 cast story, 3 'you' moment, 4 the system)
    (dt.date(2026, 12, 20), "L1 What 7 Days of Monk Mode Actually Does to Your Brain", 'next',
     ['People chose the shock over silence', "Lu's slot machine: Mo quits on day 4", 'You reach for it 96 times a day', "Dee's 3 rules"]),
    (dt.date(2026, 12, 24), "L2 Why You Can't Stop Scrolling: Lu's 3 Tricks Explained", 'plan',
     ['The slot-machine refresh', 'Lu at 2 AM', 'Your thumb moves before you decide', 'How Dee breaks the loop']),
    (dt.date(2026, 12, 27), "L3 Become Unrecognizable by 2027: The Identity Shift", 'plan',
     ["You don't rise to your goals", 'Mo vs Dee on Jan 1', 'Who you say you are', 'The 1-sentence identity']),
    (dt.date(2026, 12, 31), "L4 Why You'll Quit on January 8 (and How Not To)", 'plan',
     ['The 2nd-Friday collapse', 'The empty gym on Jan 8', "Your resolution's real enemy", 'The 1-line resolution']),
    (dt.date(2027, 1, 3), "L5 Cheap Dopamine vs Earned Dopamine: 30 Days to Rewire", 'plan',
     ['The seesaw', "Lu's cheap hits", 'Day 14 is the wall', 'Earned-dopamine list']),
    (dt.date(2027, 1, 7), "L6 What Porn Does to Your Brain in 30 Days (the Science)", 'plan',
     ['The Coolidge effect', "Lu's endless new", 'Day 7: the flatline', 'The 3-step urge plan']),
    (dt.date(2027, 1, 10), "L7 4 Minds, 365 Days: The MINDSET RACE Movie", 'plan',
     ['Who falls first', 'Ob burns out', "Lu's offer", 'Who wins']),
    (dt.date(2027, 1, 14), "L8 The Psychology of Discipline: Make Your Brain Crave Hard Things", 'plan',
     ['Dopamine comes BEFORE the reward', "Dee's boring secret", 'Why hard feels good after day 21', 'The craving recipe']),
    (dt.date(2027, 1, 17), "L9 Stop Adding Habits: Remove One a Week for 8 Weeks", 'plan',
     ['Subtraction beats addition', 'Mo adds 10 habits', 'The 1 habit to remove first', 'The 8-week list']),
    (dt.date(2027, 1, 21), "L10 The 2 Things That Quietly Erase Your Goals: Sleep and Comfort", 'plan',
     ['1 bad night = 1 lost day', 'The warm-bed trap', 'Your 11 PM self', 'The 3 sleep rules']),
    (dt.date(2027, 1, 24), "L11 The Curse of Discipline: Why Every Day Looks the Same", 'plan',
     ['Boring is the price', "Dee's 100 identical days", 'When nothing seems to change', 'How to see progress']),
    (dt.date(2027, 1, 28), "L12 How to Lock In for 90 Days: The Full System", 'plan',
     ['Day 1 vs day 90', 'The drop-off at day 21', 'What to cut first', 'The 90-day board']),
    (dt.date(2027, 1, 31), "L13 Boredom Is a Superpower: 30 Days Without Stimulation", 'plan',
     ['The default network', 'Dee stares at a wall', 'Your best ideas need empty time', 'The boredom block']),
    (dt.date(2027, 2, 4), "L14 Why Smart People Can't Focus Anymore (47 Seconds)", 'plan',
     ['2:30 to 47 seconds', '23 minutes lost', 'Tabs open in your head', 'The single-task hour']),
]
# Istanbul times (UTC+3; US Eastern = Istanbul - 8 h until 14 Mar 2027, then - 7 h)
T_REEL, T_CUT, T_CUT2 = '03:00', '16:00', '21:00'
T_LONG = {6: '18:00', 3: '22:00'}  # Sun 10 AM ET, Thu 2 PM ET
ICON = {'done': '✅', 'next': '▶', 'plan': '○'}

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
            if title in TOPICS[k]: TOPICS[k].remove(title)
        else:
            k = SERIES[d.weekday()][0]; title = TOPICS[k][used[k]]; used[k] += 1; st, note = 'plan', ''
        days.append(dict(date=d, key=k, title=title, status=st, note=note, long=long_by_day.get(d), cut=cuts.get(d)))
    for a, b in zip(days, days[1:]):
        assert a['key'] != b['key'], f"same series twice in a row: {a['date']} {b['date']}"
    return days

def name(k): return next(v[1] for v in SERIES.values() if v[0] == k)
def colour(k): return next(v[2] for v in SERIES.values() if v[0] == k)

def md(days):
    out = ["# 59-day roadmap (10 Dec 2026 - 6 Feb 2027)", "Generated by `scripts/roadmap.py` (edit the data there).",
           "Istanbul times. New reel every day 03:00 (scheduled; = 7 PM New York). LONG Sun 18:00 + Thu 22:00.",
           "4 Short cuts after every long at 16:00 (= 8 AM New York; a 2nd one that day at 21:00). ✅ done  ▶ next  ○ planned", "", "## Tree", "```",
           "Voidmind_SRD", "├── DONE (posted)"]
    for x in DONE_POSTED: out.append(f"│   ├── ✅ {x}")
    out.append("├── LONG YOUTUBE (16:9, ~10 min)")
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
    tree = ['<details open><summary><b>DONE · posted</b> <em>2</em></summary><ul>'] + [li('done', e(x)) for x in DONE_POSTED] + ['</ul></details>']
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
    open(os.path.join(ROOT, 'skills/reel-studio/references/roadmap.md'), 'w').write(md(days))
    os.makedirs(os.path.join(ROOT, 'media/roadmap'), exist_ok=True)
    open(os.path.join(ROOT, 'media/roadmap/roadmap.html'), 'w').write(page(days))
    print(len(days), 'days', {k: sum(x['key'] == k for x in days) for k in TOPICS})
