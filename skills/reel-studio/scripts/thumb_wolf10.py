"""Cover for video 10 (silent story): the hook frame (Dee, wolf shadow, red eyes on the phone) + big hook text."""
import sys, reelkit
from PIL import Image
reelkit.load('../reels/wolf10.yaml')
S, _, _ = reelkit.scenes(); sc = dict(S[0]); sc['spec'] = dict(sc['spec'], text=[])
fr = reelkit.ui.background('dark').copy(); reelkit.draw_content(fr, 4.4, sc)
lay = reelkit.text_layer("TWO WOLVES LIVE IN YOUR ROOM.", 104, 'x', maxw=960)
fr.alpha_composite(lay, (int(540 - lay.size[0] / 2), 330))
lay2 = reelkit.text_layer("You only see one.", 70, 'b', fill=(255, 80, 70), maxw=960)
fr.alpha_composite(lay2, (int(540 - lay2.size[0] / 2), 330 + lay.size[1] + 10))
fr.convert('RGB').save(sys.argv[1], quality=92); print(sys.argv[1])
