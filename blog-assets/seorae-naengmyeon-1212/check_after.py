import cv2, sys, numpy as np
from PIL import Image, ImageDraw
files = sys.argv[1:]
fr = cv2.CascadeClassifier(cv2.data.haarcascades+"haarcascade_frontalface_default.xml")
pr = cv2.CascadeClassifier(cv2.data.haarcascades+"haarcascade_profileface.xml")
for p in files:
    img = cv2.imread(p)
    h,w = img.shape[:2]
    sc = 2000/max(w,h)
    small = cv2.resize(img,(int(w*sc),int(h*sc)))
    g = cv2.equalizeHist(cv2.cvtColor(small, cv2.COLOR_BGR2GRAY))
    hits=[]
    for cas in (fr,pr):
        for sf,mn in [(1.04,3),(1.07,2)]:
            for (x,y,ww,hh) in cas.detectMultiScale(g, scaleFactor=sf, minNeighbors=mn, minSize=(14,14)):
                hits.append((x,y,ww,hh))
    # merge
    merged=[]
    for (x,y,ww,hh) in hits:
        cx,cy = x+ww/2, y+hh/2
        if not any(abs(cx-(a+b/2))<max(ww,b*0.8) and abs(cy-(c+d/2))<max(hh,d*0.8) for a,c,b,d in merged):
            merged.append((x,y,ww,hh))
    print(p, (w,h), "hits:", len(merged))
    if merged:
        im = Image.open(p).convert("RGB"); d = ImageDraw.Draw(im)
        for (x,y,ww,hh) in merged:
            box=[int(x/sc), int(y/sc), int((x+ww)/sc), int((y+hh)/sc)]
            print("   ", box)
            d.rectangle(box, outline=(255,0,0), width=5)
        im.thumbnail((1400,1400))
        im.save(p.replace(".jpg","_check.jpg"), quality=88)
