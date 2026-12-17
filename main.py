"""Retro-futuristic mission patch for an autonomous night-shift AI operator.

Standard library only: flat shapes and a 5x7 bitmap font painted into an
RGB canvas, encoded as a 1024x1024 PNG by hand.
"""
import math, os, struct, zlib
from pathlib import Path

W = H = 1024
NAVY=(11,16,38); INK=(16,24,54); CREAM=(255,241,214); ORANGE=(244,120,52)
YELLOW=(255,196,64); TEAL=(32,178,170); RED=(224,64,72); SKY=(96,200,232)
WHITE=(255,255,255)

FONT={
'A':["01110","10001","10001","11111","10001","10001","10001"],
'C':["01110","10001","10000","10000","10000","10001","01110"],
'D':["11110","10001","10001","10001","10001","10001","11110"],
'E':["11111","10000","10000","11110","10000","10000","11111"],
'F':["11111","10000","10000","11110","10000","10000","10000"],
'G':["01110","10001","10000","10111","10001","10001","01111"],
'H':["10001","10001","10001","11111","10001","10001","10001"],
'I':["01110","00100","00100","00100","00100","00100","01110"],
'L':["10000","10000","10000","10000","10000","10000","11111"],
'M':["10001","11011","10101","10101","10001","10001","10001"],
'N':["10001","11001","10101","10011","10001","10001","10001"],
'O':["01110","10001","10001","10001","10001","10001","01110"],
'P':["11110","10001","10001","11110","10000","10000","10000"],
'R':["11110","10001","10001","11110","10100","10010","10001"],
'S':["01111","10000","10000","01110","00001","00001","11110"],
'T':["11111","00100","00100","00100","00100","00100","00100"],
'U':["10001","10001","10001","10001","10001","10001","01110"],
'Y':["10001","10001","01010","00100","00100","00100","00100"],
' ':["00000"]*7,
}

class Canvas:
    def __init__(s,w,h,c): s.w,s.h,s.px=w,h,bytearray(c*(w*h))
    def rect(s,x0,y0,x1,y1,c):
        x0,x1=max(0,x0),min(s.w,x1)
        if x1<=x0: return
        row=bytes(c)*(x1-x0)
        for y in range(max(0,y0),min(s.h,y1)):
            i=(y*s.w+x0)*3; s.px[i:i+len(row)]=row
    def ellipse(s,cx,cy,rx,ry,c):
        for y in range(cy-ry,cy+ry+1):
            t=(y-cy)/ry
            if abs(t)>1: continue
            half=int(rx*math.sqrt(1-t*t)); s.rect(cx-half,y,cx+half+1,y+1,c)
    def circle(s,cx,cy,r,c): s.ellipse(cx,cy,r,r,c)
    def ring(s,cx,cy,r,width,c):
        for y in range(cy-r,cy+r+1):
            for x in range(cx-r,cx+r+1):
                if r-width <= math.hypot(x-cx,y-cy) <= r:
                    i=(y*s.w+x)*3; s.px[i:i+3]=bytes(c)
    def line(s,x0,y0,x1,y1,width,c):
        steps=max(abs(x1-x0),abs(y1-y0),1); r=max(1,width//2)
        for i in range(steps+1):
            s.circle(int(x0+(x1-x0)*i/steps),int(y0+(y1-y0)*i/steps),r,c)
    def poly(s,pts,c):
        ys=[p[1] for p in pts]
        for y in range(min(ys),max(ys)+1):
            xs=[]
            for (x0,y0),(x1,y1) in zip(pts,pts[1:]+pts[:1]):
                if (y0<=y<y1) or (y1<=y<y0):
                    xs.append(int(x0+(y-y0)*(x1-x0)/(y1-y0)))
            xs.sort()
            for a,b in zip(xs[::2],xs[1::2]): s.rect(a,y,b+1,y+1,c)
    def text(s,txt,cx,y,scale,c):
        width=len(txt)*6*scale-scale; x=cx-width//2
        for ch in txt:
            glyph=FONT[ch]
            for gy,row in enumerate(glyph):
                for gx,bit in enumerate(row):
                    if bit=='1': s.rect(x+gx*scale,y+gy*scale,x+(gx+1)*scale,y+(gy+1)*scale,c)
            x+=6*scale
    def star(s,cx,cy,r,c):
        s.poly([(cx,cy-r),(cx+r//4,cy-r//4),(cx+r,cy),(cx+r//4,cy+r//4),
                (cx,cy+r),(cx-r//4,cy+r//4),(cx-r,cy),(cx-r//4,cy-r//4)],c)
    def png(s,path):
        raw=b''.join(b'\x00'+bytes(s.px[y*s.w*3:(y+1)*s.w*3]) for y in range(s.h))
        def chunk(tag,data):
            return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data)&0xffffffff)
        ihdr=struct.pack('>IIBBBBB',s.w,s.h,8,2,0,0,0)
        path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',ihdr)+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''))

def draw():
    s=Canvas(W,H,NAVY)
    for x,y,r in [(70,90,4),(950,120,5),(110,900,4),(920,880,4),(60,500,3),(965,520,3),(200,60,3),(830,55,3)]:
        s.star(x,y,r*3,SKY)
    # Patch: stitched cream edge, orange ring, deep-space field.
    s.circle(512,512,468,CREAM); s.circle(512,512,446,ORANGE); s.circle(512,512,424,INK)
    for a in range(0,360,6):  # stitch dashes
        x=int(512+456*math.cos(math.radians(a))); y=int(512+456*math.sin(math.radians(a)))
        s.circle(x,y,4,INK)
    # Retro striped sun behind the operator, clipped by redrawn field edges.
    bands=[(300,RED),(345,ORANGE),(390,YELLOW),(435,TEAL)]
    for y,c in bands: s.rect(252,y,772,y+38,c)
    # Re-clip stripes to a disc: paint field colour outside disc r=268 @ (512,470)
    for y in range(200,745):
        dy=y-470
        if abs(dy)>268:
            s.rect(252,y,772,y+1,INK)
        else:
            half=int(math.sqrt(268**2-dy**2))
            s.rect(252,y,512-half,y+1,INK); s.rect(512+half,y,772,y+1,INK)
    for x,y in [(250,300),(790,260),(310,650),(740,640),(210,470),(820,470)]:
        s.star(x,y,16,CREAM)
    # Crescent moon, upper right.
    s.circle(742,268,58,YELLOW); s.circle(772,248,52,INK)
    # Orbit ring sweeping past the operator.
    for a in range(0,360):
        t=math.radians(a)
        x=int(512+330*math.cos(t)); y=int(512+118*math.sin(t)-20*math.cos(t))
        if y>430: s.circle(x,y,7,SKY)
    s.star(842,600,22,YELLOW)
    # Title.
    s.text("NIGHT SHIFT",512,148,7,CREAM)
    s.text("OPERATOR",512,218,6,ORANGE)
    # Antenna + star.
    s.line(512,330,512,292,12,CREAM); s.star(512,278,24,YELLOW)
    # Headset band and ear cups.
    s.ring(512,478,168,26,RED)
    s.rect(330,452,382,548,RED); s.rect(642,452,694,548,RED)
    s.circle(356,500,17,YELLOW); s.circle(668,500,17,YELLOW)
    # Robot head: cream shell, dark visor, glowing eyes, grille mouth.
    s.rect(372,330,652,618,CREAM)
    s.rect(404,372,620,540,INK)
    s.circle(466,452,34,TEAL); s.circle(558,452,34,TEAL)
    s.circle(466,452,15,CREAM); s.circle(558,452,15,CREAM)
    for i in range(5): s.rect(472+i*20,498,484+i*20,522,YELLOW)
    s.circle(430,410,10,ORANGE); s.circle(594,410,10,ORANGE)
    # Mic boom to the mouth.
    s.line(668,548,586,592,12,RED); s.circle(580,594,15,YELLOW)
    # Body: teal suit, chest clock stuck at 3 a.m., collar.
    s.poly([(402,618),(622,618),(682,812),(342,812)],TEAL)
    s.poly([(462,618),(562,618),(512,680)],CREAM)
    s.circle(512,722,42,CREAM); s.ring(512,722,42,8,INK)
    s.line(512,722,512,694,8,INK); s.line(512,722,534,722,8,RED)
    s.circle(512,722,7,RED)
    # Bottom banner with the line.
    s.poly([(196,806),(828,806),(868,852),(828,968),(196,968),(156,852)],CREAM)
    s.poly([(212,822),(812,822),(842,856),(812,952),(212,952),(182,856)],ORANGE)
    s.text("NIGHT SHIFT TURNED",512,826,5,WHITE)
    s.text("MY SLEEP SCHEDULE",512,866,5,WHITE)
    s.text("INTO A RUMOR",512,906,5,INK)
    return s

def main():
    out=Path(os.environ.get("MAKEFUN_OUTPUT_DIR","/output"))
    out.mkdir(parents=True,exist_ok=True)
    draw().png(out/"entry.png")

if __name__=="__main__":
    main()
