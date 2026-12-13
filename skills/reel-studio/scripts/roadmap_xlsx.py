"""Excel copy of the video list (user 13 Dec): media/plans/video-list.xlsx
Sheets: Shorts (posted + made + planned, numbered), Long videos (66-day series).
He can download it from GitHub, edit in Excel and upload it back; Claude then reads his changes
and syncs roadmap.py. Re-running this keeps his 'Notes' column (matched by #). Run: python3 roadmap_xlsx.py"""
import datetime as dt, os
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation
import roadmap as R

OUT = os.path.join(R.ROOT, 'media/plans/video-list.xlsx')
FILL = {'Posted': 'C8F7C5', 'Made': 'FFF1B8', 'Not made': 'FFFFFF'}
STATUSES = ['Posted', 'Made', 'Not made']

def rows():
    out = []
    SER = {5: 'MINDSET RACE', 6: 'MINDSET RACE', 7: 'VERSUS', 8: 'BRAIN LAB', 9: 'VERSUS', 10: 'FABLE', 11: 'EXPERIMENT'}
    for num, t, w in R.POSTED:
        d, tm = w.replace('YT ', '').rsplit(' ', 1)
        out.append([num, t, SER.get(num, ''), d + ' 2026', tm, '', 'Posted'])
    num = R.POSTED[-1][0]
    for x in R.build():
        if x['status'] == 'done': continue
        if x['title'].startswith('Video '):
            vn = int(x['title'].split(':')[0].split()[1]); t = x['title'].split(': ', 1)[1]
        else:
            num = max(num, 13) + 1; vn = num; t = x['title']
        ready = '' if x['status'] == 'sched' else (x['date'] - dt.timedelta(days=R.READY_DAYS)).strftime('%a %d %b')
        out.append([vn, t, R.name(x['key']), x['date'].strftime('%a %d %b %Y'), R.T_REEL, ready,
                    'Made' if x['status'] == 'sched' else 'Not made'])
    return out

def sheet(ws, head, data, widths, notes, status_col=None):
    ws.append(head + ['Notes'])
    for c in ws[1]:
        c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='1F2937')
    for r in data:
        ws.append(r + [notes.get(str(r[0]), '')])
        if status_col is not None:
            for c in ws[ws.max_row]: c.fill = PatternFill('solid', fgColor=FILL.get(r[status_col], 'FFFFFF'))
    for i, w in enumerate(widths + [40]):
        ws.column_dimensions[chr(65 + i)].width = w
    ws.freeze_panes = 'A2'; ws.auto_filter.ref = ws.dimensions
    for row in ws.iter_rows(min_row=2):
        for c in row: c.alignment = Alignment(vertical='center', wrap_text=True)

def old_notes(name):
    if not os.path.exists(OUT): return {}
    wb = load_workbook(OUT)
    if name not in wb.sheetnames: return {}
    ws = wb[name]; h = [c.value for c in ws[1]]
    if 'Notes' not in h: return {}
    i = h.index('Notes')
    return {str(r[0]): r[i] for r in ws.iter_rows(min_row=2, values_only=True) if r[0] is not None and r[i]}

def main():
    wb = Workbook(); ws = wb.active; ws.title = 'Shorts'
    data = rows()
    sheet(ws, ['#', 'Video', 'Series', 'YouTube publish (Istanbul)', 'Time', 'Ready by', 'Status'],
          data, [6, 48, 16, 24, 8, 14, 11], old_notes('Shorts'), status_col=6)
    dv = DataValidation(type='list', formula1='"' + ','.join(STATUSES) + '"', allow_blank=True)
    ws.add_data_validation(dv); dv.add(f'G2:G{ws.max_row}')
    wl = wb.create_sheet('Long videos')
    longs = [[t.split()[0], t.split(' ', 1)[1], d.strftime('%a %d %b %Y'), R.T_LONG[d.weekday()],
              (d - dt.timedelta(days=R.READY_DAYS)).strftime('%a %d %b'), 'Not made'] for d, t, s, cl in R.LONG]
    sheet(wl, ['Episode', 'Title [closest old topic]', 'YouTube publish (Istanbul)', 'Time', 'Ready by', 'Status'],
          longs, [9, 60, 24, 8, 14, 11], old_notes('Long videos'))
    wi = wb.create_sheet('Read me')
    for line in ['YouTube is the only source of truth (posted = on the YouTube channel).',
                 'Every video is READY 2 days before its publish date, then scheduled on YouTube.',
                 'Status: Posted / Made / Not made. Edit freely; write anything in Notes.',
                 'To change: download from GitHub (media/plans/video-list.xlsx), edit, upload back',
                 '(GitHub > Add file > Upload files), then tell Claude "sync the Excel".']:
        wi.append([line])
    wi.column_dimensions['A'].width = 100
    os.makedirs(os.path.dirname(OUT), exist_ok=True); wb.save(OUT)
    print('ok', OUT, len(data), 'shorts', len(longs), 'longs')

if __name__ == '__main__':
    main()
