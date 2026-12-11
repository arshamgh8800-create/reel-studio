"""Cover for the TEST SKIT 'Just one video': hook frame (Mo in bed, 11:00 PM, phone light) + big hook text."""
import sys, reelkit
reelkit.load('../reels/onemore.yaml')
S, _, _ = reelkit.scenes(); sc = dict(S[0]); sc['spec'] = dict(sc['spec'], args=dict(S[0]['spec']['args'], clock=None))
fr = reelkit.ui.background('dark').copy(); reelkit.draw_content(fr, 1.0, sc)
lay = reelkit.text_layer('"JUST ONE VIDEO."', 110, 'x', maxw=960)
sh = reelkit.text_layer('"JUST ONE VIDEO."', 110, 'x', fill=(0, 0, 0), maxw=960).filter(reelkit.ImageFilter.GaussianBlur(8))
fr.alpha_composite(sh, (int(540 - lay.size[0] / 2) + 4, 260)); fr.alpha_composite(lay, (int(540 - lay.size[0] / 2), 250))
lay2 = reelkit.text_layer("11:00 PM", 76, 'b', fill=(255, 210, 90), maxw=960)
fr.alpha_composite(lay2, (int(540 - lay2.size[0] / 2), 270 + lay.size[1]))
fr.convert('RGB').save(sys.argv[1], quality=92); print(sys.argv[1])
