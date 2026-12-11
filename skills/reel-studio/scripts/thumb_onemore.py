"""Cover for the TEST SKIT v2 '5 alarms': 6:00 AM frame (Mo shocked, phone ringing) + big hook text."""
import sys, reelkit
reelkit.load('../reels/onemore.yaml')
S, _, _ = reelkit.scenes(); sc = dict(S[3]); sc['spec'] = dict(sc['spec'], args=dict(S[3]['spec']['args'], clock=None))
fr = reelkit.ui.background('dark').copy(); reelkit.draw_content(fr, 0.8, sc)
for txt, size, y, fill in (("5 ALARMS.", 130, 230, (255, 255, 255)), ("5 MINUTES APART.", 76, 380, (255, 210, 90))):
    lay = reelkit.text_layer(txt, size, 'x', fill=fill, maxw=980)
    sh = reelkit.text_layer(txt, size, 'x', fill=(0, 0, 0), maxw=980).filter(reelkit.ImageFilter.GaussianBlur(8))
    fr.alpha_composite(sh, (int(540 - lay.size[0] / 2) + 4, y + 8)); fr.alpha_composite(lay, (int(540 - lay.size[0] / 2), y))
fr.convert('RGB').save(sys.argv[1], quality=92); print(sys.argv[1])
