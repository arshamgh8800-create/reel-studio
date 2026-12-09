"""Background removal for thumbnails / covers (rembg, CPU). Usage: python3 cutout.py in.jpg out.png"""
import sys
from rembg import remove, new_session
from PIL import Image
remove(Image.open(sys.argv[1]).convert('RGB'), session=new_session('u2net')).save(sys.argv[2])
