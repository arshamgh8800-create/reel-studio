"""Cover for video 11 (EXPERIMENT the wall): Dee at the blank wall next to the ZAP button + big hook text (inside the 3:4 grid crop)."""
import sys, reelkit
reelkit.load('../reels/wall11.yaml')
S, _, _ = reelkit.scenes(); sc = dict(S[0]); sc['spec'] = dict(sc['spec'], pill=None, args={k: v for k, v in sc['spec']['args'].items() if k != 'timer'})
fr = reelkit.ui.background('light').copy(); reelkit.draw_content(fr, 4.4, sc)
lay = reelkit.text_layer("15 MINUTES. NOTHING.", 104, 'x', fill=reelkit.INK, maxw=960)
fr.alpha_composite(lay, (int(540 - lay.size[0] / 2), 420))
lay2 = reelkit.text_layer("Most men chose a shock.", 64, 'b', fill=(220, 50, 40), maxw=960)
fr.alpha_composite(lay2, (int(540 - lay2.size[0] / 2), 420 + lay.size[1] + 24))
fr.convert('RGB').save(sys.argv[1], quality=92); print(sys.argv[1])
