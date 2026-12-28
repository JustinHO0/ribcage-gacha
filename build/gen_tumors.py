from PIL import Image
import random, math

PAL = [
 ('#2a1a22','#d78f8f','#a65a5e','#f6cdc0','#7c3b57'), # lung
 ('#241c36','#9a86c9','#67549a','#cbbdf0','#3c2e63'), # nerve
 ('#2b161b','#bb4a4b','#7e2c33','#e58b7d','#5c1e2a'), # heart
 ('#2b2118','#c99a55','#93672f','#eed3a0','#6f4a20'), # liver
 ('#2c2924','#ddd3bf','#a89f88','#f8f2e2','#7d7360'), # marrow
 ('#152a2a','#5fa391','#3e7268','#a2dfc8','#28514e'), # vessel
 ('#222616','#9aa35c','#6c753e','#ced593','#4a522c'), # gut
 ('#2a1a26','#d6a0ac','#a06e86','#f2cfd2','#c9b46a'), # teratoma
]
SEEDS = [11, 23, 37, 41, 59, 67, 73, 89]
LOBES = [
 [(8,8,4.6),(4.5,10.5,2.6)],           # lung: big + lobe
 [(8,7.4,3.9),(4.2,5,2.2),(11.5,10.2,2.4)],
 [(7.6,8.2,4.4),(10.8,5.2,2.3)],
 [(8.2,8,4.2),(4.6,6.2,2.4),(11.4,10.6,2.2)],
 [(7.6,8,4.0),(11,6.4,2.0),(5,11,2.2)],
 [(8,8,4.2),(5,4.8,2.3),(11.4,5.6,2.0),(11,11.4,2.3)],
 [(8,7.6,4.0),(4.6,10.6,2.5),(10.6,11.6,2.1)],
 [(8,8,4.5),(5,5.2,2.4),(11,11,2.2)],
]

def gen(i):
    rng = random.Random(SEEDS[i])
    outline, base, shade, hi, accent = PAL[i]
    mask = [[False]*16 for _ in range(16)]
    for cx, cy, r in LOBES[i]:
        for y in range(16):
            for x in range(16):
                d = math.hypot(x+0.5-cx, y+0.5-cy)
                bump = 1.0 + 0.22*math.sin((math.degrees(math.atan2(y+0.5-cy, x+0.5-cx)) + i*70) / 28.0)
                if d < r*bump + (0.35 if rng.random() < 0.25 else -0.1):
                    mask[y][x] = True
    # keep 1px margin for outline
    for y in range(16):
        for x in range(16):
            if x in (0,15) or y in (0,15): mask[y][x] = False
    img = [[None]*16 for _ in range(16)]
    # fill
    for y in range(16):
        for x in range(16):
            if not mask[y][x]: continue
            # normal-ish: light from top-left
            t = (x*0.55 + y*0.85) / 14.0
            edge = any(not mask[y+dy][x+dx] for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)) if 0<=x+dx<16 and 0<=y+dy<16)
            c = base
            if edge and (x*0.55 + y*0.85) < 8.2: c = hi
            elif t > 0.68: c = shade
            elif t > 0.58 and rng.random() < 0.6: c = shade
            elif edge and (x*0.55+y*0.85) > 9: c = shade
            # dither speckle
            if c == base and rng.random() < 0.12: c = shade
            img[y][x] = c
    # accent veins: random walk
    pts = [(x,y) for y in range(16) for x in range(16) if mask[y][x]]
    for k in range(4):
        x, y = rng.choice(pts)
        for step in range(rng.randint(2,4)):
            if mask[y][x] and img[y][x] in (base, shade): img[y][x] = accent
            dx, dy = rng.choice([(1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,1),(1,-1)])
            nx, ny = x+dx, y+dy
            if 0<=nx<16 and 0<=ny<16 and mask[ny][nx]: x, y = nx, ny
    if i == 7:  # teratoma: tooth + yellow patch
        for (px,py,c) in [(6,6,'#c9b46a'),(7,6,'#c9b46a'),(7,7,'#c9b46a'),(9,9,'#f8f2e2'),(10,9,'#f8f2e2'),(10,10,'#d9c7a2')]:
            if mask[py][px]: img[py][px] = c
    # outline
    out = [[None]*16 for _ in range(16)]
    for y in range(16):
        for x in range(16):
            if mask[y][x]: out[y][x] = img[y][x]
            else:
                if any(mask[y+dy][x+dx] for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)) if 0<=x+dx<16 and 0<=y+dy<16):
                    out[y][x] = outline
    im = Image.new('RGBA', (16,16), (0,0,0,0))
    for y in range(16):
        for x in range(16):
            if out[y][x]:
                r,g,b = int(out[y][x][1:3],16), int(out[y][x][3:5],16), int(out[y][x][5:7],16)
                im.putpixel((x,y),(r,g,b,255))
    return im

atlas = Image.new('RGBA', (16*8, 16), (0,0,0,0))
for i in range(8):
    atlas.paste(gen(i), (i*16, 0))
atlas.save('/tmp/tumor_atlas.png')
# preview: dark brown bg + 10x zoom + labels row
bg = Image.new('RGBA', (16*8+8, 16+8), (105,86,81,255))
for i in range(8): bg.paste(gen(i), (4+i*16, 4), gen(i))
bg.resize((bg.width*9, bg.height*9), Image.NEAREST).save('/tmp/tumor_preview.png')
print('ok', atlas.size)
