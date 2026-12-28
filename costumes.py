# MiaoBreak · Jeffry＆Lumos
"""Vector parts for the illustrated visitors. Render one SVG at the requested size.
Both GTK and the Windows compiler use the same geometry, including the blinking eyes.
"""
from math import cos, radians, sin

INK = "#613f39"
MILK = "#fff9ea"
GOLD = "#ffcd54"
PINK = "#ff8792"
RED = "#ee624f"
MINT = "#65cbb1"
LEAF = "#80b65a"
BLUE = "#65bfe2"
NAVY = "#3c5577"
LILAC = "#b499e2"
ORANGE = "#ff9e4a"
COCOA = "#a86140"


def path(d, fill="none", stroke=INK, width=6):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>'


def oval(x, y, rx, ry, color, stroke=INK, width=6):
    return (f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{color}" '
            f'stroke="{stroke}" stroke-width="{width}"/>')


def dot(x, y, r, color, stroke=INK, width=6):
    return oval(x, y, r, r, color, stroke, width)


def rect(x, y, w, h, corner, color, stroke=INK, width=6):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{corner}" '
            f'fill="{color}" stroke="{stroke}" stroke-width="{width}"/>')


def place(shape, x=0, y=0, angle=0, size=1):
    return f'<g transform="translate({x} {y}) rotate({angle}) scale({size})">{shape}</g>'


def star(fill=GOLD):
    return path("M0-35L11-12L36-10L18 8L21 32L0 20L-21 32L-18 7L-36-10L-11-12Z", fill, INK, 4)


def heart(fill=RED):
    return path("M0 30C-75-6-19-52 0-16C19-52 75-6 0 30Z", fill, INK, 4)


def flower(color):
    petals = ''.join(place(oval(0, -18, 14, 22, color, color, 2), angle=72*i) for i in range(5))
    return petals + dot(0, 0, 13, GOLD, COCOA, 3)


def leaf():
    return path("M0 0Q-49 2-52-40Q-5-50 0 0Z", LEAF, INK, 4) + path("M0 0L-32-23", "none", "#426c4a", 4)


def hat(style, a, b):
    # Origin at the forehead. The brow stays clear of the blinking eye overlay.
    if style == "chef":
        return (path("M-81 24L-95-25C-163-45-95-113-54-77Q0-143 54-77C95-113 163-45 95-25L81 24Z", MILK)
                + path("M-31-41L-22-4M31-41L22-4", "none", "#e8c7a8", 8)
                + rect(-85,-9,170,34,14,a))
    if style == "crown":
        return (path("M-76 19L-102-68L-44-41L0-98L42-41L102-68L76 19Z", GOLD)
                + rect(-83,-6,166,32,14,ORANGE) + place(star(a),y=-29,size=.72)
                + dot(-102,-68,10,MILK)+dot(102,-68,10,MILK)+dot(0,-98,10,MILK))
    if style in ("beret", "pilot", "rail"):
        out = (path("M-94 21C-246-27 21-157 134-50Q168-14 92 22Z",a)
               + path("M-100-8Q0-29 100-8L96 23Q0 9-96 23Z",b))
        if style == "beret":
            return path("M-5-76L-14-106","none",INK,13) + out
        wings = path("M-21-41L-92-63Q-86-18-22-16M21-41L92-63Q86-18 22-16", GOLD)
        return (out + path("M-94 15Q0 77 94 15Q0-2-94 15", NAVY)
                + (wings if style=="pilot" else "") + place(star(),y=-29,size=.88))
    if style == "cap":
        return (dot(0,-84,14,b) + path("M-123 11Q-90-105 11-84Q101-82 121 12Z",a)
                + path("M-41-1Q-40-76 2-83Q45-58 49 0Z",MILK)
                + path("M-105 6Q37-23 134 9Q237 60 93 47Q-8 12-105 22Z",b)
                + place(star(a),y=-37,size=.62))
    if style == "knit":
        return (path("M-136 7Q-114-101 0-80Q113-101 136 7Z",a)+dot(0,-85,27,b)
                + path("M-68-20L-56-58M-25-19L-21-57M22-18L18-57M65-21L53-57","none",MILK,8)
                + rect(-144,-15,288,51,22,b))
    if style == "band":
        return (path("M102 12Q150-79 200-58L176-18L217-3L154 28Z",b)
                + path("M-159 14Q0-29 159 14L168 63Q0 23-168 63Z",a)
                + path("M-155 38Q0-3 155 38","none",MILK,9))
    if style == "brim":
        return (path("M-112 11L-80-79Q-73-97-40-83L0-70L51-91Q80-96 90-63L117 9Z",a)
                + path("M-99-27Q0-5 106-26L117 9H-112Z",b)
                + path("M-199-16Q-100 19 0 1Q108-2 197-20Q188 65 10 44Q-191 62-199-16Z",a))
    if style == "phones":
        return (path("M-174 123C-207-169 229-139 173 123","none",INK,33)
                + path("M-174 123C-207-169 229-139 173 123","none",a,19)
                + ''.join(rect(x,-2+78,65,111,30,b)+rect(x+13,91,39,83,16,a) for x in (-214,149)))
    if style == "mask":
        return (rect(-157,-7,314,35,17,a)
                + ''.join(oval(x,4,66,47,b)+oval(x,4,51,32,BLUE)
                          +path(f"M{x-29} 8l22-21m5 22l12-12","none",MILK,7) for x in (-72,72)))
    if style == "bow":
        bow = path("M0 0C-131-112-113 103 0 18Q135 105 94-21Q65-57 0 0Z",a)+dot(0,6,26,b)
        return place(bow,83,-2,12)
    if style == "witch":
        return (path("M-111 16Q-58-135 76-103L124-73L67-68L117 18Z",a)
                + path("M-92-21L88-36L105-7H-101Z",b) + oval(0,12,164,30,a) + place(star(b),y=-16))
    if style == "santa":
        return path("M-110 12Q-36-186 138-38L162 2L60-31L104 19Z",RED)+dot(162,3,32,MILK)+rect(-136,-12,268,52,24,MILK)
    if style == "dragon":
        horn = path("M-99 6Q-125-80-55-99L-67-57L-28-75L-48 4Z",GOLD)
        return (horn + '<g transform="scale(-1 1)">'+horn+'</g>'
                + oval(0,6,138,47,a) + dot(-66,-26,32,MILK)+dot(66,-26,32,MILK)
                + dot(-62,-21,14,INK)+dot(62,-21,14,INK)+rect(-57,-17,114,59,27,GOLD)
                + dot(-23,8,6,INK)+dot(23,8,6,INK))
    if style == "sprout":
        return place(leaf(),-2,6,0,1.8)+place(leaf(),3,6,107,1.6)
    if style == "bloom":
        return ''.join(place(flower(c),x,y,i*25,s) for i,(x,y,c,s) in enumerate(
            ((-102,16,a,.83),(92,18,a,.94),(-50,-6,b,1),(44,-7,b,1.05),(0,-8,a,1.1))))
    if style == "moon":
        return path("M44-93C-77-123-90 41 26 22Q84 14 74-51C15 1-6-75 44-93Z",GOLD) + place(star(MILK),56,-59,14,.64)
    if style == "straw":
        return path("M-180 14L-4-91L181 16Q0-7-180 14Z",a)+path("M-74-4L0-91L71-4","none",b,7)+dot(1,-90,14,b)
    raise KeyError(style)


def prop(key, a, b):
    # Each prop is an original miniature drawn around (0, 0) between the paws.
    if key == "coffee":
        return (oval(0,54,132,17,b)+oval(86,-4,37,33,MILK)+oval(88,-3,19,16,a)
                + path("M-87-42H85Q84 58 0 54Q-87 54-87-42Z",MILK)
                + oval(0,-39,86,20,COCOA)+place(heart(a),y=8,size=.72))
    if key == "painter":
        return (path("M-66 54Q-165-10-72-58Q-15-85 60-54Q142-19 67 14Q39 17 26 45Q10 78-66 54Z","#ffda96")
                + oval(42,-10,22,13,MILK)
                + ''.join(dot(x,y,14,c,INK,3) for x,y,c in ((-78,-16,RED),(-38,-37,BLUE),(11,-41,MINT),(-51,21,LILAC),(-8,30,PINK)))
                + place(rect(-8,-46,16,101,6,BLUE)+path("M-12-45Q-33-75 3-94Q17-78 10-45Z",RED),88,3,28))
    if key == "melody":
        return (rect(-111,-57,222,115,19,a)+rect(-83,-33,166,54,9,MILK)
                + dot(-43,-6,19,b)+dot(43,-6,19,b)+path("M-65 55L-53 33H54L66 55Z",b))
    if key == "pilot":
        return (path("M-97 14L-116-52H-86L-46-7H70Q136-3 117 19Q109 34-77 31Z",MILK)
                +path("M-24 5L-63-65H-31L42 4M-27 20L-68 63H-19L41 20",a)
                + dot(77,13,9,BLUE))
    if key == "explorer":
        return (dot(0,0,73,ORANGE)+dot(0,0,58,MILK)+path("M-21-12L30-48L21 12Z",RED)
                + path("M-21-12L-30 48L21 12Z",NAVY)+dot(0,0,8,GOLD))
    if key == "rail":
        return (rect(-81,-64,162,113,27,a)+rect(-66,-38,132,44,9,MILK)
                + path("M0-37V6M-87 57H87","none",INK,9)+dot(-49,29,11,GOLD)+dot(49,29,11,GOLD)
                + rect(-26,-57,52,10,4,b,INK,3))
    if key == "diver":
        return (path("M66 0L119-43L106 0L119 43Z",a)+oval(-9,0,85,55,ORANGE)
                +path("M-32-53Q-12 0-32 53L-5 55Q13 0-5-55Z",MILK)
                +dot(-63,-10,7,INK)+path("M16-12Q49-24 42 9Q34 30 16 11Z",GOLD))
    if key == "cowboy":
        return (path("M-105-31Q-39-79 86-19L60 66H-71Z",b)
                +place(star(),size=1.53)+dot(0,0,17,ORANGE))
    if key == "hiker":
        return (rect(-36,-68,72,46,20,b)+rect(-100,-37,200,98,26,a)
                +rect(-78,9,156,54,17,b)+rect(-16,0,32,29,7,GOLD))
    if key == "polar":
        return (oval(0,-4,59,70,NAVY)+oval(0,13,45,47,MILK)+dot(-21,-24,5,MILK)
                + dot(21,-24,5,MILK)+path("M-13-7L0-18L14-7L0 5Z",ORANGE)
                +rect(-58,1,116,19,9,a)+oval(-32,58,21,10,GOLD)+oval(32,58,21,10,GOLD))
    if key == "camera":
        return (rect(-52,-66,104,34,8,INK)+rect(-106,-44,212,107,13,a)
                +rect(-89,-28,35,19,5,MILK)+dot(8,9,51,MILK)+dot(8,9,39,NAVY)
                +dot(-3,-3,10,MILK,MILK)+dot(25,20,5,BLUE,BLUE))
    if key == "camp":
        return (dot(0,-44,35,b)+rect(-70,-31,140,86,34,"#ffe8a2")
                +rect(-78,45,156,20,8,a)+rect(-65,-47,130,23,9,a)
                +path("M-29 44Q-38 9-6-16Q-3 19 16 6Q48 43 15 46Z",ORANGE))
    if key == "orbit":
        return (dot(0,0,67,LILAC)+oval(0,0,132,18,"none",GOLD,11)
                +path("M-67 0A67 67 0 0 1 67 0",LILAC,"none")
                +path("M-34-35H21M-2 41H30","none",MILK,10)+place(star(),100,-49,19,.66))
    if key == "ramen":
        return (path("M-106-25Q-76 75 0 57Q76 75 106-25Z",a)+oval(0,-25,106,22,ORANGE)
                +path("M28-31L115-92M47-29L131-71","none",INK,7)+oval(-43,-32,27,20,MILK)
                +dot(-46,-32,10,GOLD,ORANGE,3)+path("M-51 15H50","none",MILK,10))
    if key == "sushi":
        return (rect(-102,-26,204,80,34,MILK)+rect(-116,-57,232,59,21,ORANGE)
                +path("M-89-4L-50-54M-36-4L3-54M18-4L57-54M71-4L104-49","none",MILK,8)
                +rect(-18,-58,36,112,4,"#334b50"))
    if key == "boba":
        return (path("M14 1L41-89","none",INK,22)+path("M14 1L41-89","none",a,10)
                +path("M-65-44H65L50 64H-50Z","#ffcc94")+rect(-75,-49,150,19,9,MILK)
                +''.join(dot(x,y,9,INK) for x,y in ((-32,39),(-6,48),(27,39),(6,20),(-23,12))))
    if key == "melon":
        return (path("M-106-46A107 107 0 0 0 106-46Z",LEAF)
                +path("M-88-45A89 89 0 0 0 88-45Z","#ff7469",MILK,6)
                +path("M-48-16L-45-10M0 7V13M39-12L44-18","none",INK,9))
    if key == "pizza":
        return (path("M-110-30Q0-77 110-30L1 68Z",GOLD)+path("M-108-35Q0-86 108-35","none",INK,29)
                +path("M-108-35Q0-86 108-35","none",ORANGE,17)+dot(-41,-19,15,RED)
                +dot(32,-18,16,RED)+dot(0,20,12,RED))
    if key == "pancake":
        return (oval(0,49,129,17,MILK)+''.join(oval(0,i,92,24,"#efac51") for i in (30,8,-14,-35))
                +path("M-61-39Q-13-66 25-40L45-28V12Q24 23 25-15L-32-20Z","#c47138")
                +rect(-20,-65,50,27,6,"#fff49f"))
    if key == "peach":
        return (place(leaf(),1,-26,0,1.12)+place(leaf(),1,-30,105)
                +path("M0 65C-163 18-66-98 0-35C69-102 164 25 0 65Z","#ffadb3")
                +path("M0-35Q22-17 13 15M-62-12L-56-19","none","#e36978",7))
    if key == "corn":
        return (rect(-59,-71,118,135,52,GOLD)+path("M-44-25H43M-43 4H42M-15-57V16M16-57V16","none",ORANGE,6)
                +path("M0 65Q-91 80-92-25Q-16-14 0 65M0 65Q91 80 92-25Q16-14 0 65",LEAF))
    if key == "matcha":
        return (oval(0,49,125,14,MINT)+path("M-75-19L-55 50H55L75-19Z",MILK)
                +oval(0,-19,75,20,LEAF)+place(leaf(),0,-14,-6)+place(leaf(),0,-16,107))
    if key == "pudding":
        return (oval(0,45,117,19,MILK)+path("M-82 40L-55-43H55L82 40Q0 62-82 40Z",GOLD)
                +path("M-65-17L-55-46Q2-64 55-46L65-17Q7 1-65-17Z",COCOA)
                +dot(0,-58,20,RED)+path("M5-76L18-95"))
    if key == "baseball":
        return (dot(0,0,70,MILK)+path("M-43-51Q-8 0-43 51M43-51Q8 0 43 51","none",RED,6)
                +path("M-42-30L-21-23M-35 0H-16M-42 30L-21 23M42-30L21-23M35 0H16M42 30L21 23","none",RED,5))
    if key == "tennis":
        return (rect(-122,-8,105,25,9,b)+oval(8,-4,78,59,a)+oval(8,-4,65,47,MILK)
                +path("M-32-37V26M0-50V39M31-45V26M-48-23H64M-55 7H64M-40 25H59","none",a,4)
                +dot(86,16,42,"#c0e555")+path("M49 10Q98 27 97-23","none",MILK,6))
    if key == "basket":
        return dot(0,0,70,ORANGE)+path("M-67 0H67M0-68V68M-49-45Q4 0-49 45M49-45Q-4 0 49 45")
    if key == "swim":
        return (oval(0,7,114,55,RED)+path("M-104-15Q-120 8-104 28M104-15Q120 8 104 28M-22-40H22M-22 53H22","none",MILK,16)
                +oval(0,7,59,24,BLUE)+place(heart(),0,3,0,.63))
    if key == "weights":
        return (rect(-105,-10,210,27,7,MILK)
                +''.join(rect(x,y,30,-2*y,9,c) for x,y,c in ((-120,-37,a),(-92,-54,b),(90,-37,a),(62,-54,b))))
    if key == "boxing":
        glove = (rect(-44,18,89,50,11,MILK)+rect(-53,-64,106,95,39,RED)
                 +oval(36,2,22,28,RED)+place(star(GOLD),0,-27,0,.6))
        return place(glove,-60,-2,8)+'<g transform="scale(-1 1)">'+place(glove,-60,-2,8)+'</g>'
    if key == "run":
        return (dot(0,0,68,a)+rect(-17,-83,34,20,7,b)+dot(0,0,54,MILK)
                +path("M0-37V0L29 15","none",INK,9)+dot(0,0,8,RED))
    if key == "soccer":
        return (dot(0,0,70,MILK)+path("M0-29L29-9L17 24H-17L-29-9Z",NAVY)
                +path("M0-26V-65M28-8L65-20M-28-8L-65-20M16 22L37 54M-16 22L-37 54")
                +path("M-20-63L0-49L20-63M-65-37L-50-20L-68-4M65-37L50-20L68-4M23 63L29 42L52 46M-23 63L-29 42L-52 46",NAVY))
    if key == "skate":
        return (dot(-70,30,23,ORANGE)+dot(70,30,23,ORANGE)
                +path("M-125-37Q-80-11 0-11Q80-11 125-37Q128 18 0 17Q-128 18-125-37Z",a)
                +place(star(b),y=-12,size=.76))
    if key == "champion":
        return (oval(-73,-22,33,37,GOLD)+oval(73,-22,33,37,GOLD)
                +path("M-75-64H75Q68 6 15 24L18 50H-18L-15 24Q-70 2-75-64Z",GOLD)
                +rect(-60,41,120,22,6,COCOA)+place(star(MILK),y=-25,size=.82))
    if key == "sprout":
        return (path("M-60-9H60L45 57H-45Z","#ed8c60")+rect(-69,-17,138,24,8,ORANGE)
                +place(leaf(),0,-13,-12,1.33)+place(leaf(),0,-13,102,1.43)+place(heart(),y=30,size=.52))
    if key == "moth":
        wing = (path("M0-13C-55-120-165-49-69 3C-135 59-27 91 0 19",a)
                +dot(-58,-33,17,b)+dot(-43,30,11,MILK))
        return wing+'<g transform="scale(-1 1)">'+wing+'</g>'+oval(0,3,13,48,COCOA)+path("M0-35L-26-63M0-35L26-63")
    if key == "rain":
        return (path("M0-72V43Q-39 85-37 26","none",INK,11)
                +path("M-111-4C-106-85 106-85 111-4Q85-25 55-3Q3-29-53-3Q-87-27-111-4",GOLD)
                +path("M-49-9Q-48-39 0-63Q44-45 58-6Q3-29-49-9Z",RED))
    if key == "lotus":
        return (oval(0,12,81,49,LEAF)+''.join(dot(i,-26,31,LEAF)+dot(i,-25,20,MILK)+dot(i,-25,8,INK) for i in (-47,47))
                +path("M-24 15Q0 42 24 15")+dot(-49,15,9,PINK,PINK)+dot(49,15,9,PINK,PINK))
    if key == "luna":
        return (rect(-74,-56,148,115,38,"#d68232")+rect(-74,-68,148,111,40,GOLD)
                +place(flower(ORANGE),y=-13,size=1.2))
    if key == "pumpkin":
        return (rect(-10,-81,20,38,8,LEAF)+oval(-39,1,56,59,ORANGE)+oval(39,1,56,59,ORANGE)
                +oval(0,3,46,64,ORANGE)+path("M-56-2L-37-26L-19-2ZM19-2L37-26L56-2ZM-42 19L-18 29L0 18L21 29L42 19Q0 68-42 19",INK))
    if key == "maple":
        return (path("M0 68V28L-40 37L-34 17L-87-11L-61-19L-67-43L-26-31L-27-54L-14-42L0-77L14-42L27-54L26-31L67-43L61-19L87-11L34 17L40 37L0 28Z",RED)
                +path("M0 17V-38M0 11L-43-16M0 11L43-16","none",GOLD,6))
    if key == "santa":
        return (rect(-74,-23,148,87,13,a)+path("M0-26C-124-38-44-113 0-26Q49-102 65-52Q66-20 0-26",RED)
                +rect(-86,-34,172,32,8,b)+rect(-16,-34,32,98,6,GOLD))
    if key == "frost":
        return (oval(0,22,66,46,MILK)+dot(0,-28,46,MILK)+dot(-16,-35,4,INK)+dot(16,-35,4,INK)
                +path("M0-23L35-17L0-11Z",ORANGE)+rect(-53,1,106,19,9,RED)+dot(0,42,4,INK))
    if key == "dragon":
        return (rect(-34,-71,68,30,9,ORANGE)+rect(-34,33,68,30,9,ORANGE)+oval(0,0,86,56,RED)
                +oval(0,0,59,55,RED,GOLD,5)+place(flower(GOLD),size=.85))
    raise KeyError(key)


# A coat, headpiece, two accent colors and a pose for each new character.
# Coats: 0 ginger, 1 tuxedo, 2 silver tabby, 3 calico, 4 milk, 5 lilac, 6 chocolate point.
OUTFITS = {
    "coffee": (6, "beret", MINT, NAVY, 1),
    "painter": (3, "beret", RED, ORANGE, 2),
    "melody": (5, "phones", LILAC, NAVY, 0),
    "pilot": (2, "pilot", BLUE, NAVY, 1),
    "explorer": (0, "brim", "#ffda88", LEAF, 2),
    "rail": (1, "rail", NAVY, ORANGE, 0),
    "diver": (4, "mask", MINT, GOLD, 1),
    "cowboy": (6, "brim", "#da925c", RED, 2),
    "hiker": (3, "cap", LEAF, GOLD, 0),
    "polar": (2, "knit", BLUE, PINK, 2),
    "camera": (4, "bow", RED, GOLD, 0),
    "camp": (0, "knit", ORANGE, MINT, 1),
    "orbit": (1, "phones", MILK, BLUE, 2),
    "ramen": (0, "band", RED, MILK, 1),
    "sushi": (1, "chef", NAVY, ORANGE, 0),
    "boba": (6, "bow", LILAC, PINK, 2),
    "melon": (2, "cap", RED, LEAF, 0),
    "pizza": (3, "chef", RED, LEAF, 2),
    "pancake": (4, "beret", GOLD, ORANGE, 0),
    "peach": (4, "bloom", PINK, MILK, 1),
    "corn": (0, "straw", GOLD, LEAF, 2),
    "matcha": (5, "bow", LEAF, MILK, 0),
    "pudding": (6, "crown", RED, ORANGE, 1),
    "baseball": (1, "cap", BLUE, NAVY, 0),
    "tennis": (4, "band", LEAF, ORANGE, 1),
    "basket": (0, "phones", RED, NAVY, 2),
    "swim": (2, "mask", ORANGE, BLUE, 0),
    "weights": (6, "band", MINT, NAVY, 0),
    "boxing": (3, "band", NAVY, RED, 2),
    "run": (4, "cap", ORANGE, RED, 1),
    "soccer": (1, "band", GOLD, LEAF, 2),
    "skate": (5, "cap", MINT, PINK, 0),
    "champion": (0, "crown", MINT, RED, 1),
    "sprout": (2, "sprout", MINT, ORANGE, 1),
    "moth": (5, "bloom", PINK, GOLD, 0),
    "rain": (1, "brim", GOLD, BLUE, 2),
    "lotus": (0, "straw", LEAF, GOLD, 0),
    "luna": (4, "moon", LILAC, GOLD, 1),
    "pumpkin": (5, "witch", NAVY, ORANGE, 0),
    "maple": (6, "knit", RED, ORANGE, 1),
    "santa": (3, "santa", RED, MINT, 2),
    "frost": (4, "knit", MINT, BLUE, 0),
    "dragon": (1, "dragon", RED, GOLD, 0),
}


def face(coat, smile):
    fur, spot = [
        ("#ffbf70", "#e78945"), (MILK, "#435167"), ("#c1d2dc", "#7d91a8"),
        (MILK, "#ef904f"), (MILK, "#ffccb7"), ("#e5d8fa", "#b391d3"),
        ("#ffe4b4", "#94604c"),
    ][coat]
    outline = ("M228 223Q207 148 237 78Q248 58 275 73L344 125Q401 115 457 125"
               "L530 70Q556 57 566 84Q588 143 572 223Q605 282 552 326"
               "Q506 364 400 362Q273 364 229 314Q199 281 228 223Z")
    head = f'<defs><clipPath id="face"><path d="{outline}"/></clipPath></defs>'
    head += path(outline,fur,"none") + '<g clip-path="url(#face)">'
    if coat in (0, 2, 5):
        head += path("M314 124L359 116Q349 220 314 124M375 110H425Q400 262 375 110"
                     "M441 116L486 124Q451 220 441 116M210 221Q345 242 208 249"
                     "M590 221Q455 242 592 249M217 271Q309 270 211 294M583 271Q491 270 589 294",spot,"none")
        head += path("M227 304Q298 330 363 264Q401 220 437 264Q502 330 573 304L556 374H237Z",MILK,"none")
    elif coat in (1, 3, 4):
        head += path("M185 42H404Q390 252 197 263Z",spot,"none")
        head += path("M403 50H628V224Q483 218 403 50","#4d5160" if coat==3 else spot,"none")
        if coat == 1:
            head += path("M170 41H626V247Q515 198 494 213Q417 229 399 177Q376 236 285 213L187 258Z",spot,"none")
    else:
        head += path("M205 52H351L211 224ZM589 224L449 52H610Z",spot,"none")
        head += oval(400,250,132,82,"#cc9a72","none")+oval(400,287,59,34,"#ffe5c3","none")
    head += "</g>" + path(outline,"none",INK,7)
    head += path("M251 174L261 103L312 143ZM486 145L540 103L550 174Z","#ffa7a1",INK,5)
    head += path("M252 260L183 245M250 279L178 284M548 260L617 245M550 279L622 284","none",INK,5)
    head += oval(282,286,29,14,"#ff9e91","none")+oval(518,286,29,14,"#ff9e91","none")
    head += path("M273 281L269 289M287 281L283 289M513 281L509 289M527 281L523 289","none","#ffd3b8",4)
    head += path("M307 254Q325 230 343 254M457 254Q475 230 493 254","none",INK,8)
    if smile==1:
        head += path("M376 289Q399 345 424 289L400 276Z",PINK)
    elif smile==2:
        head += oval(412,295,13,16,PINK)
    return head+path("M365 280Q383 305 400 278Q417 305 435 280")+path("M391 270H409L400 278Z",INK)


def waving_paw():
    pads = ''.join(oval(x,y,10,14,PINK,"none") for x,y in ((-45,-15),(-19,-43),(14,-47),(42,-24)))
    return (path("M-44 75Q-73 39-67 8Q-94-39-56-43Q-46-86-8-71"
                 "Q29-94 43-54Q82-50 68-5Q66 36 113 72Z",MILK,INK,7)
            +pads+path("M-23 9C-29-26 20-27 27 9Q51 51 0 38Q-55 58-23 9Z",PINK,"none"))


def kitten_svg(key):
    outfit = OUTFITS[key]
    return illustration(outfit, prop(key, outfit[2], outfit[3]))


def illustration(outfit, accessory):
    coat, style, a, b, pose = outfit
    art = ['<svg xmlns="http://www.w3.org/2000/svg" width="800" height="460" viewBox="0 0 800 460" '
           'stroke-linecap="round" stroke-linejoin="round">']
    spark = path("M0-29Q2-4 23 0Q3 2 0 29Q-3 3-23 0Q-3-4 0-29",MILK,"none")
    art += [place(spark,104,185),place(spark,142,150,0,.59),place(spark,678,222,0,.72)]
    badge = star(GOLD) if style in ("pilot","crown","moon","witch","dragon","rail") else heart(PINK)
    art.append(place(badge,668,123,16,.97))
    art.append(path("M227 415Q224 298 400 315Q561 298 577 415Z",a))
    art.append(path("M260 325L401 385L542 325L499 416H301Z",b))
    art.append(face(coat,pose))
    angle = -6 if style in ("beret","cap","pilot","witch","brim") else 0
    art.append(place(hat(style,a,b),400,126,angle))
    if pose:
        wave = place(waving_paw(),165,337,-16,1.03)
        art.append(wave if pose==1 else '<g transform="translate(800 0) scale(-1 1)">'+wave+'</g>')
    art.append(path("M0 460Q75 386 401 399Q725 386 800 460Z","#fffdf7","none"))
    center = (400,453,347)[pose]
    art.append(place(accessory,center,377,(0,6,-6)[pose],.92))
    paw = oval(0,0,54,39,MILK,INK,7)+path("M-16 37V22M16 37V22","none",INK,5)
    if pose != 1:
        art.append(place(paw,center-113,399,-7))
    if pose != 2:
        art.append(place(paw,center+113,399,7))
    art.append("</svg>")
    return ''.join(art).encode()


def render_kitten(key, width, height):
    from gi.repository import GdkPixbuf
    loader = GdkPixbuf.PixbufLoader.new_with_type("svg")
    loader.set_size(width, height)
    loader.write(kitten_svg(key))
    loader.close()
    return loader.get_pixbuf()
