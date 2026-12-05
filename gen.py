from PIL import Image, ImageDraw, ImageFont
import os, textwrap

W = 1024
SAND = (246, 231, 193); SAND2 = (255, 246, 220); PAPER = (255, 251, 236)
INK = (17, 17, 17); MAG = (204, 0, 102); MAGD = (150, 0, 76)
TEAL = (6, 78, 74); TEAL2 = (10, 107, 98); OCEAN = (8, 63, 77)
LAND = (242, 212, 146); WHITE = (255, 255, 255); GOLD = (232, 163, 23)
RED = (205, 45, 38); BLUE = (35, 95, 170); SKY = (168, 216, 234)
GREEN = (52, 140, 74); GREY = (105, 105, 105); LGREY = (205, 205, 205)
FD = "/usr/share/fonts/truetype/noto/"
def F(name, size): return ImageFont.truetype(FD + name, size)
def fb(s): return F("NotoSans-CondensedBold.ttf", s)
def fx(s): return F("NotoSans-CondensedBlack.ttf", s)
def fr(s): return F("NotoSans-Condensed.ttf", s)
def fm(s): return F("NotoSans-CondensedMedium.ttf", s)
def fsb(s): return F("NotoSans-CondensedSemiBold.ttf", s)

img = Image.new("RGB", (W, W), SAND)
d = ImageDraw.Draw(img)

def rect(x, y, w, h, fill, outline=None, width=1):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=fill, outline=outline, width=width)
def ell(x, y, w, h, fill, outline=None, width=1):
    d.ellipse([x, y, x + w, y + h], fill=fill, outline=outline, width=width)
def poly(pts, fill, outline=None, width=1):
    d.polygon(pts, fill=fill, outline=outline, width=width)
def line(pts, fill, width=3): d.line(pts, fill=fill, width=width, joint="curve")
def txt(x, y, s, font, fill=INK, anchor="la"):
    d.text((x, y), s, font=font, fill=fill, anchor=anchor)
def tw(s, font): return d.textlength(s, font=font)
def wrap(s, font, maxw):
    words, lines, cur = s.split(), [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if tw(t, font) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = wd
    if cur: lines.append(cur)
    return lines
def block(x, y, s, font, maxw, lh, fill=INK, maxlines=9):
    ls = wrap(s, font, maxw)[:maxlines]
    for i, l in enumerate(ls): txt(x, y + i * lh, l, font, fill)
    return y + len(ls) * lh
def badge(x, y, n, fill=MAG):
    ell(x, y, 24, 24, fill, WHITE, 2)
    txt(x + 12, y + 12, str(n), fb(15), WHITE, "mm")
def tagbar(x, y, w, label, fill):
    rect(x, y, w, 22, fill)
    txt(x + 8, y + 11, label, fb(14), WHITE, "lm")

# ---------- world map (whole world, simplified continents) ----------
def draw_map(x, y, w, h, pins):
    rect(x, y, w, h, OCEAN, WHITE, 2)
    for i in range(1, 6): line([(x + w * i / 6, y), (x + w * i / 6, y + h)], (20, 90, 105), 1)
    for i in range(1, 4): line([(x, y + h * i / 4), (x + w, y + h * i / 4)], (20, 90, 105), 1)
    def P(lon, lat): return (x + (lon + 180) / 360 * w, y + (82 - lat) / 145 * h)
    lands = [
        [(-168,66),(-140,70),(-125,71),(-110,68),(-95,69),(-85,66),(-80,73),(-75,62),(-65,50),(-55,47),(-65,44),(-70,42),(-74,39),(-76,35),(-80,32),(-81,26),(-84,30),(-89,30),(-94,29),(-97,26),(-97,22),(-94,18),(-90,21),(-87,21),(-88,16),(-83,9),(-79,9),(-83,15),(-92,15),(-97,16),(-105,20),(-110,24),(-114,29),(-117,33),(-122,37),(-124,46),(-130,54),(-145,60),(-158,58),(-165,60)],
        [(-79,9),(-75,11),(-64,10),(-52,5),(-44,-3),(-35,-8),(-39,-13),(-40,-22),(-48,-26),(-52,-33),(-58,-39),(-65,-41),(-65,-45),(-67,-50),(-68,-55),(-71,-54),(-74,-50),(-73,-44),(-72,-37),(-70,-30),(-70,-20),(-75,-15),(-79,-8),(-80,-4),(-77,1),(-77,4)],
        [(-10,36),(-2,37),(0,39),(3,42),(7,44),(10,44),(12,46),(18,40),(16,38),(20,40),(23,36),(26,38),(28,41),(23,45),(28,45),(30,46),(28,48),(22,50),(18,56),(12,56),(8,57),(5,58),(5,60),(10,59),(18,59),(21,60),(25,66),(30,70),(40,68),(50,69),(68,70),(90,75),(110,74),(130,72),(150,70),(170,67),(178,65),(162,60),(156,52),(142,50),(140,40),(135,35),(129,33),(122,31),(120,25),(110,20),(108,12),(104,6),(100,6),(98,10),(94,17),(91,22),(86,20),(80,13),(77,8),(72,20),(66,25),(61,25),(57,27),(52,29),(48,30),(50,25),(55,24),(59,22),(55,17),(48,14),(43,12),(40,15),(38,20),(35,28),(36,36),(30,36),(27,37),(22,37),(19,40),(15,38),(12,44),(8,44),(3,43),(-2,44),(-9,43),(-9,37)],
        [(-17,15),(-10,31),(-5,35),(10,37),(20,32),(30,31),(34,28),(38,22),(40,15),(43,12),(48,11),(51,12),(48,5),(42,-2),(40,-10),(36,-20),(33,-27),(26,-34),(19,-35),(17,-32),(14,-22),(12,-15),(13,-5),(9,4),(4,6),(-8,5),(-13,8),(-17,12)],
        [(113,-22),(114,-28),(115,-34),(118,-35),(124,-33),(130,-32),(136,-35),(140,-38),(145,-38),(150,-37),(153,-30),(153,-25),(150,-22),(146,-19),(142,-11),(142,-14),(141,-17),(136,-15),(135,-12),(132,-11),(130,-13),(126,-14),(122,-17),(118,-20)],
        [(130,31),(133,34),(137,35),(140,36),(141,40),(142,44),(140,42),(139,38),(136,35),(131,33)],
        [(-45,60),(-40,63),(-32,68),(-22,70),(-20,76),(-30,82),(-45,80),(-55,76),(-58,68),(-52,60)],
        [(167,-45),(172,-41),(174,-37),(176,-38),(174,-41),(169,-46)],
        [(95,5),(100,0),(105,-3),(110,-4),(115,-2),(120,-1),(125,-2),(131,-3),(136,-2),(141,-3),(146,-6),(150,-9),(147,-9),(142,-8),(136,-7),(131,-4),(125,-4),(119,-5),(112,-7),(106,-6),(100,-2),(97,2)],
    ]
    for land in lands: poly([P(a, b) for a, b in land], LAND, (190, 150, 80), 1)
    for n, lon, lat, dx, dy in pins:
        px, py = P(lon, lat); px += dx; py += dy
        ell(px - 9, py - 9, 18, 18, MAG, WHITE, 2)
        txt(px, py, str(n), fb(12), WHITE, "mm")

# ---------- 13 large scenes ----------
def scene(x, y, w, h, kind):
    skies = {"papua":(255,214,150),"hormuz":(255,190,140),"jobs":(190,220,245),
             "sarov":(210,215,225),"ukraine":(200,205,215),"gaza":(190,225,240),
             "transcript":(245,230,200),"india":(255,225,170),"bitcoin":(30,30,55),
             "openai":(25,45,80),"court":(235,220,195),"sub":(20,80,110),
             "saudi":(255,220,170)}
    rect(x, y, w, h, skies.get(kind, SKY))
    cx, cy = x + w / 2, y + h / 2
    u = min(w, h) / 100.0
    if kind == "papua":
        poly([(x,y+h),(x+w*.3,y+h*.25),(x+w*.55,y+h)], (70,120,70))
        poly([(x+w*.35,y+h),(x+w*.68,y+h*.15),(x+w,y+h)], (45,95,60))
        ell(cx-16*u, y+8*u, 32*u, 32*u, GOLD)
        for i, hx in enumerate([.18,.42,.66]):
            bx, by = x+w*hx, y+h*.72
            rect(bx, by, 30*u, 20*u, (150,95,55))
            poly([(bx-4*u,by),(bx+15*u,by-16*u),(bx+34*u,by)], (90,55,30))
        line([(x+6,y+h-6),(x+w-6,y+h-6)], INK, 3)
    elif kind == "hormuz":
        rect(x, y+h*.62, w, h*.38, (20,110,150))
        for i in range(4):
            line([(x+8+i*8, y+h*.72+i*7),(x+w-10, y+h*.72+i*7)], (140,210,235), 3)
        for sx, sc in [(.08,1.0),(.55,.8)]:
            bx, by = x+w*sx, y+h*.5
            poly([(bx,by),(bx+95*u*sc,by),(bx+82*u*sc,by+18*u),(bx+12*u,by+18*u)], INK)
            rect(bx+18*u, by-14*u, 42*u*sc, 14*u, RED)
            rect(bx+66*u*sc, by-24*u, 14*u, 24*u, WHITE, INK, 1)
            for ox, fh in [(0,34),(16,46),(32,30)]:
                poly([(bx+(20+ox)*u,by-12*u),(bx+(28+ox)*u,by-(12+fh)*u),(bx+(38+ox)*u,by-12*u)], (240,110,20))
                poly([(bx+(24+ox)*u,by-12*u),(bx+(29+ox)*u,by-(8+fh*.6)*u),(bx+(34+ox)*u,by-12*u)], GOLD)
        rect(x+w-78, y+4, 74, 24, MAG)
        txt(x+w-41, y+16, "CLAIM", fx(19), WHITE, "mm")
    elif kind == "jobs":
        for i, bh in enumerate([.55,.7,.45,.18]):
            rect(x+w*(.12+i*.2), y+h*(.88-bh), w*.13, h*bh, BLUE if i<3 else RED)
        line([(x+w*.1,y+h*.3),(x+w*.45,y+h*.22),(x+w*.72,y+h*.5),(x+w*.9,y+h*.78)], RED, 6)
        poly([(x+w*.9,y+h*.86),(x+w*.82,y+h*.68),(x+w*.97,y+h*.68)], RED)
        txt(x+w-10, y+6, "-6,000", fx(26), RED, "ra")
        line([(x+8,y+h*.88),(x+w-8,y+h*.88)], INK, 3)
    elif kind == "sarov":
        rect(x, y+h*.72, w, h*.28, (120,125,130))
        rect(x+w*.12, y+h*.42, w*.5, h*.32, (170,175,180), INK, 2)
        rect(x+w*.68, y+h*.3, w*.12, h*.44, (140,145,150), INK, 2)
        for i in range(5): rect(x+w*(.17+i*.09), y+h*.52, w*.05, h*.1, GOLD)
        for ox, fh in [(0,40),(18,55),(36,36)]:
            poly([(x+w*.3+ox*u,y+h*.42),(x+w*.36+ox*u,y+h*.42-fh*u),(x+w*.42+ox*u,y+h*.42)], (240,110,20))
        ell(x+w*.62, y+6, 34*u, 20*u, (90,90,95)); ell(x+w*.72, y+2, 30*u, 18*u, (120,120,125))
        pass
    elif kind == "ukraine":
        rect(x, y+h*.74, w, h*.26, (100,105,95))
        rect(x+w*.1, y+h*.45, w*.55, h*.3, (160,150,135), INK, 2)
        rect(x+w*.72, y+h*.28, w*.1, h*.47, (130,125,115), INK, 2)
        for i in range(4): rect(x+w*(.15+i*.12), y+h*.55, w*.07, h*.1, GOLD)
        dx, dy = x+w*.78, y+h*.18
        ell(dx-8*u, dy-6*u, 16*u, 12*u, INK)
        for ox, oy in [(-18,-12),(18,-12),(-18,10),(18,10)]:
            line([(dx,dy),(dx+ox*u,dy+oy*u)], INK, 3)
            ell(dx+ox*u-7*u, dy+oy*u-4*u, 14*u, 8*u, GREY)
        line([(dx-10*u,dy+8*u),(x+w*.45,y+h*.42)], RED, 4)
        ell(x+w*.36, y+h*.3, 30*u, 24*u, (240,110,20))
    elif kind == "gaza":
        rect(x, y+h*.6, w, h*.4, (70,160,200))
        for i, tx in enumerate([.06,.34,.62]):
            bx, by = x+w*tx, y+h*.62
            poly([(bx,by),(bx+22*u,by-34*u),(bx+44*u,by)], WHITE if i!=1 else (240,220,190))
            poly([(bx+16*u,by),(bx+22*u,by-20*u),(bx+28*u,by)], INK)
        for i in range(3):
            line([(x+6,y+h*(.72+i*.1)),(x+w-6,y+h*(.72+i*.1))], (190,230,250), 4)
        ell(x+w*.8, y+8, 26*u, 26*u, GOLD)
    elif kind == "transcript":
        rect(cx-34*u, y+10*u, 68*u, h-20*u, WHITE, INK, 2)
        for i in range(5): line([(cx-24*u,y+(26+i*13)*u),(cx+24*u,y+(26+i*13)*u)], LGREY, 4)
        line([(cx-26*u,y+18*u),(cx+26*u,y+h-18*u)], RED, 7)
        line([(cx+26*u,y+18*u),(cx-26*u,y+h-18*u)], RED, 7)
        txt(x+8, y+h-24, "UK", fx(20), BLUE); txt(x+w-8, y+h-24, "FR", fx(20), MAG, "ra")
    elif kind == "india":
        rect(x+w*.15, y+h*.38, w*.7, h*.42, (245,240,225), INK, 2)
        poly([(x+w*.1,y+h*.38),(cx,y+h*.14),(x+w*.9,y+h*.38)], (180,60,40))
        for i in range(5): rect(x+w*(.22+i*.13), y+h*.46, w*.06, h*.3, (200,180,150))
        txt(cx, y+h*.2, "%", fx(30), WHITE, "ma")
        line([(x+w*.72,y+h*.72),(x+w*.9,y+h*.3)], GREEN, 7)
        poly([(x+w*.9,y+h*.2),(x+w*.8,y+h*.36),(x+w*.97,y+h*.38)], GREEN)
        pass
    elif kind == "bitcoin":
        line([(x+8,y+h*.2),(x+w*.35,y+h*.38),(x+w*.62,y+h*.62),(x+w*.9,y+h*.84)], RED, 6)
        poly([(x+w*.92,y+h*.92),(x+w*.8,y+h*.73),(x+w*.98,y+h*.75)], RED)
        ell(cx-30*u, cy-38*u, 60*u, 60*u, GOLD, (180,120,10), 3)
        txt(cx, cy-8*u, "B", fx(46), (120,75,0), "mm")
    elif kind == "openai":
        rect(cx-36*u, cy-36*u, 72*u, 72*u, (20,160,150), WHITE, 2)
        for i in range(5):
            px = cx + (-28+i*14)*u
            line([(px,cy-36*u),(px,cy-48*u)], GOLD, 4); line([(px,cy+36*u),(px,cy+48*u)], GOLD, 4)
            py = cy + (-28+i*14)*u
            line([(cx-36*u,py),(cx-48*u,py)], GOLD, 4); line([(cx+36*u,py),(cx+48*u,py)], GOLD, 4)
        txt(cx, cy, "AI", fx(38), WHITE, "mm")
        line([(x+8,y+h-14),(x+w*.4,y+h-14),(x+w*.65,y+h-30),(x+w-8,y+h-30)], GOLD, 5)
    elif kind == "court":
        rect(x+w*.12, y+h*.3, w*.76, h*.5, (245,240,225), INK, 2)
        poly([(x+w*.08,y+h*.3),(cx,y+h*.1),(x+w*.92,y+h*.3)], (120,85,50))
        for i in range(4): rect(x+w*(.2+i*.17), y+h*.4, w*.07, h*.34, (200,180,150))
        line([(x+w*.62,y+h*.78),(x+w*.88,y+h*.52)], (110,70,35), 8)
        rect(x+w*.78, y+h*.4, 30*u, 16*u, (110,70,35))
        pass
    elif kind == "sub":
        rect(x, y+h*.55, w, h*.45, (15,90,140))
        for i in range(3): line([(x+6,y+h*(.66+i*.11)),(x+w-6,y+h*(.66+i*.11))], (130,200,230), 3)
        ell(x+w*.08, y+h*.42, w*.78, h*.3, (95,115,130))
        poly([(x+w*.82,y+h*.45),(x+w*.97,y+h*.38),(x+w*.97,y+h*.68),(x+w*.82,y+h*.64)], (95,115,130))
        rect(x+w*.38, y+h*.28, w*.18, h*.18, (95,115,130))
        for i in range(5): ell(x+w*(.2+i*.12), y+h*.53, 9*u, 9*u, GOLD)
        txt(x+w-6, y+5, "8,700t", fx(19), WHITE, "ra")
    elif kind == "saudi":
        rect(x, y+h*.78, w, h*.22, (225,190,130))
        for i, bx in enumerate([.12,.3,.48]):
            rect(x+w*bx, y+h*(.5-i*.08), w*.13, h*(.3+i*.08), (240,235,220), INK, 1)
        line([(x+w*.05,y+h*.2),(x+w*.55,y+h*.42)], RED, 6)
        poly([(x+w*.58,y+h*.44),(x+w*.46,y+h*.34),(x+w*.5,y+h*.52)], RED)
        ell(x+w*.56, y+h*.3, 34*u, 34*u, (240,140,30))
        txt(cx, y+h*.3+17*u, "X", fx(26), WHITE, "mm")
        line([(x+w*.85,y+h*.8),(x+w*.68,y+h*.5)], TEAL2, 5)
        txt(x+w-6, y+5, "2nd NIGHT", fb(14), MAGD, "ra")

# ---------- stories: pool facts only, numbers exact ----------
HEROES = [
 (1, "INDONESIA - PAPUA", MAG, "papua", "Papua toll put at 64 after unrest",
  "Police Fri: 62 dead in Papua + 2 Kendari = 64; 69 injured, 11,111 displaced. Wamena 39 dead. Unrest mainly 1-2 Dec.",
  "Reuters - AP - OFFICIAL"),
 (2, "IRAN - HORMUZ - CLAIM", RED, "hormuz", "IRGC: 3 tankers hit mines, burned",
  "Claimed Fri: 2 north of Khasab, 1 near Musandam overnight. No names/casualties; NOT independently verified.",
  "AP - Arab News - CLAIM"),
 (3, "UNITED STATES - JOBS", BLUE, "jobs", "US payrolls fall 6,000 in November",
  "Released Fri vs forecast +90,000. Jobless 4.1% to 4.0% as labour force shrank. Oct revised +144,000.",
  "Reuters - BLS - OFFICIAL"),
]
CARDS = [
 (4, "RUSSIA - SAROV - Reuters/AP", "sarov", "5 killed at nuclear-arms research centre",
  "Powder blast Thu, disclosed Fri; radiation normal, conv. site."),
 (5, "UKRAINE - WAR - Reuters/Gen. Staff", "ukraine", "Ukraine says it hit Sverdlov plant",
  "Dzerzhinsk into Fri; Arsenal-53 targeted; 2 sites damaged."),
 (6, "GAZA - AID - Anadolu/ANTARA", "gaza", "Displacement sites called 'disaster zones'",
  "Committee Fri urged higher ground; 22,500 tents figure Thu."),
 (7, "RUSSIA - UK/FRANCE - Reuters/AP", "transcript", "Row over Burnham-Macron transcript grows",
  "Fri: Casey says transcript fake; France summoned official."),
 (8, "INDIA - RATES - RBI/Reuters", "india", "RBI raises repo rate to 6.00%",
  "Fri +50bp from 5.50%, MPC 5-1. Oct inflation 6.09%, above 6% limit."),
 (9, "MARKETS - CRYPTO - CoinDesk/Reuters", "bitcoin", "Bitcoin tests $50,000 on Friday",
  "About $51,100 Fri snapshot, lowest since Aug 2024. BTC ETFs -$715.6m Thu."),
 (10, "TECH - OPENAI - WSJ/Investopedia", "openai", "OpenAI revenue flat near $50bn",
  "WSJ Fri: ~$50bn to Nov, flat ~2 months, ~20% under Q4 target."),
 (11, "SOUTH KOREA - COURTS - Reuters/Yonhap", "court", "Yoon sentence cut 30 to 23 years",
  "Seoul Fri, drone case. Kim 23 yrs; Yeo 10 yrs."),
 (12, "NORTH KOREA - SUB - Reuters/Yonhap", "sub", "8,700t nuclear sub nearing exterior finish",
  "Assessment Fri: final stage; reactor timing unclear."),
 (13, "SAUDI - HOUTHI - Al Jazeera/Gulf News", "saudi", "Saudi intercepts Houthi cruise missile",
  "Toward Riyadh Fri, 2nd night; debris injuring 4 was Thu."),
]
ALSO = [
 "OECD lifts world growth to 3.2% in 2026, 3.3% in 2027-28 - OECD/Reuters",
 "EU duties: China tyres 23.89-24.01%, thermal paper 28.8-70.5% - Reuters/MLex",
 "Mercosur leaders meet in Montevideo amid Milei-Lula tension - Reuters/CNA",
 "Abby Choi ex-husband + 2 ex-in-laws jailed for life, Hong Kong - AP/BBC",
 "Ethiopia: amended constitution effective 8 Dec, parliament Fri - Fana/EBC",
 "France+UK lead Paris talks, ~40 states, on Russia 'shadow fleet' - Reuters",
 "Estonia: would close Baltic to Russia if it attacks EU/NATO - RND/DW",
 "Kyiv mourning day Fri; power sometimes 700MW of 1,600MW needed - Reuters",
 "Trump: Putin not expected at Florida G20, 14-15 Dec - AP/NY Post",
 "Japan weighs 70tn yen ($439bn) 5-yr defence budget; undecided - Reuters",
 "Six EU public banks plan at least 500m euro defence funds - Reuters",
 "Kioxia files US listing draft; buyback up to 25%, 2.2tn yen - Reuters",
 "Brent about $93, gold about $3,735/oz, Friday snapshot - Moneycontrol",
 "Verstappen fastest Abu Dhabi FP1 1:26.381; Leclerc +0.254 - BBC/F1i",
 "Valverde extends Real Madrid contract to 30 June 2031 - Real Madrid/Reuters",
 "M5.3 quake 12:47 UTC, 113km NW of Lata, Solomon Islands - USGS",
]
PINS = [(1,141,-4,0,0),(2,56,27,4,4),(3,-98,39,2,4),(4,43,55,10,-4),(5,44,56,-8,-10),
        (6,34,32,0,4),(7,38,56,-12,2),(8,78,21,0,0),(9,-74,41,10,-8),(10,-122,38,-8,-4),
        (11,127,37,-6,6),(12,128,40,8,-6),(13,47,25,-6,6)]
DATECHECK = [
 "Gonzalez back in Venezuela - Thu",
 "Carney Canada 2030 target miss - Thu",
 "Kyiv mall attack, 4 dead - Thu",
 "WMO El Nino warning - Thu",
 "Jensen Huang Senate testimony - Thu",
 "1-tanker Hormuz claim - Thu / 1 Dec",
 "Houthi debris injured 4, Riyadh - Thu",
 "Gaza 22,500 tents figure - Thu",
]

# ---------- ticker (top, magenta) ----------
rect(0, 0, W, 36, MAG)
tick = "FRI 4 DEC 2026  |  PAPUA TOLL 64  |  HORMUZ CLAIM: 3 TANKERS  |  US PAYROLLS -6,000  |  RBI 6.00%  |  BITCOIN ~$51,100"
txt(W/2, 18, tick, fb(19), WHITE, "mm")

# ---------- left teal panel: map + date check ----------
rect(0, 36, 292, 732, TEAL)
rect(0, 36, 292, 6, GOLD)
txt(14, 52, "THE WORLD, PINNED", fx(25), WHITE)
txt(14, 82, "13 scenes - pin numbers match story numbers", fsb(14), SAND)
draw_map(12, 104, 268, 176, PINS)
txt(14, 288, "Whole world. Europe/Russia pins cluster:", fsb(13), SAND)
txt(14, 306, "4 Sarov  5 Ukraine  7 transcript row", fb(14), WHITE)
# date check box
rect(12, 330, 268, 300, SAND2, MAG, 3)
rect(12, 330, 268, 34, MAG)
txt(146, 347, "DATE CHECK - NOT FRIDAY", fx(19), WHITE, "mm")
txt(22, 372, "3 Dec quarantine: excluded, not Friday news.", fsb(14), INK)
yy = 400
for item in DATECHECK:
    txt(22, yy, "x", fb(15), MAG)
    txt(38, yy, item, fsb(15), INK)
    yy += 26
txt(22, yy + 2, "Friday developments are labelled Fri.", fb(14), MAGD)
rect(12, 642, 268, 112, (4, 58, 54), GOLD, 2)
txt(146, 656, "29 STORIES", fx(30), GOLD, "mm")
txt(146, 692, "13 scenes + 16 also - every story sourced", fsb(14), WHITE, "mm")
txt(146, 714, "CLAIM = unverified. Thu figures labelled Thu.", fb(14), SAND, "mm")
txt(146, 736, "Numbers exactly as reported Friday.", fsb(14), WHITE, "mm")

# ---------- right grid: 3 heroes ----------
rect(292, 36, 732, 732, SAND)
for i, (n, tag, col, kind, head, deck, src) in enumerate(HEROES):
    x, y, w, h = 302 + i * 240, 46, 232, 238
    dark = (i != 1)
    rect(x, y, w, h, (24, 24, 28) if dark else PAPER, INK, 2)
    tagbar(x, y, w, tag, col)
    scene(x + 2, y + 24, w - 4, 78, kind)
    badge(x + 6, y + 28, n, col)
    hy = block(x + 9, y + 106, head, fb(21), w - 18, 22, WHITE if dark else INK, 2)
    block(x + 9, hy + 3, deck, fm(15), w - 18, 16, SAND if dark else (35, 35, 35), 4)
    txt(x + 9, y + h - 8, src, fb(13), (255, 150, 200) if dark else MAGD, "lb")

# ---------- right grid: 10 cards ----------
for i, (n, tag, kind, head, deck) in enumerate(CARDS):
    x = 302 + (i % 2) * 360
    y = 292 + (i // 2) * 96
    w, h = 352, 92
    dark = ((i // 2) + (i % 2)) % 2 == 0
    rect(x, y, w, h, (6, 60, 56) if dark else PAPER, INK, 2)
    scene(x + 2, y + 2, 100, h - 4, kind)
    badge(x + 6, y + 6, n, TEAL if i % 2 == 0 else MAG)
    tx = x + 110
    txt(tx, y + 5, tag, fb(12), (255, 150, 200) if dark else MAGD)
    hy = block(tx, y + 19, head, fb(18), w - 118, 18, WHITE if dark else INK, 2)
    block(tx, hy + 2, deck, fm(14), w - 118, 16, SAND if dark else (35, 35, 35), 2)

# ---------- ALSO strip: 16 more, two columns ----------
rect(0, 768, W, 150, TEAL)
rect(0, 768, W, 5, MAG)
txt(14, 778, "ALSO ON FRIDAY - 16 MORE", fx(20), GOLD)
txt(1010, 780, "14-29", fb(16), SAND, "ra")
for i, item in enumerate(ALSO):
    x = 14 + (i // 8) * 512
    y = 806 + (i % 8) * 14
    txt(x, y, str(14 + i), fb(14), (255, 150, 200))
    txt(x + 30, y, item, fsb(14), WHITE)

# ---------- masthead (bottom, black) ----------
rect(0, 918, W, 106, INK)
rect(0, 918, W, 5, GOLD)
txt(18, 930, "WORLD NEWS IN ONE IMAGE", fb(18), MAG)
# magenta on black is low contrast; overpaint in bright pink-gold for legibility
txt(18, 930, "WORLD NEWS IN ONE IMAGE", fb(18), (255, 120, 190))
txt(16, 950, "FRIDAY 4 DECEMBER 2026", fx(52), WHITE)
txt(1010, 936, "29 STORIES", fx(30), GOLD, "ra")
txt(1010, 972, "3 heroes - 13 scenes - 16 also", fsb(17), SAND, "ra")
txt(1010, 994, "Sources on every story", fsb(16), WHITE, "ra")

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
img.save(out, optimize=True)
print(out, os.path.getsize(out), img.size)
