# MiaoBreak · Jeffry＆Lumos
"""Publisher-side miniatures for the rooftop band, craft room, stationery shop and theatre."""
from costumes import (BLUE, COCOA, GOLD, INK, LEAF, LILAC, MILK, MINT, NAVY, ORANGE,
                      PINK, RED, dot, flower, heart, leaf, oval, path, place, rect, star)

TEAL = "#288c8c"
PLUM = "#765189"
PEARL = "#d9edf7"
HONEY = "#ffd999"
ROSE = "#d64b72"
ICE = "#9be5ed"

outfits = {
    "band_guitar": (0, "brim", TEAL, GOLD, 0),
    "band_drum": (3, "band", RED, GOLD, 1),
    "band_keys": (1, "bow", LILAC, MILK, 0),
    "band_brass": (6, "rail", NAVY, RED, 2),
    "band_shakers": (5, "bloom", PINK, GOLD, 1),
    "band_record": (2, "phones", TEAL, MINT, 0),
    "band_mic": (4, "beret", ROSE, PINK, 2),
    "band_accordion": (0, "cap", BLUE, MILK, 0),
    "band_triangle": (1, "knit", NAVY, ICE, 1),
    "band_lyre": (5, "moon", PLUM, GOLD, 0),

    "craft_yarn": (4, "knit", MINT, TEAL, 0),
    "craft_shears": (2, "cap", ORANGE, MINT, 1),
    "craft_lamb": (6, "bow", RED, PINK, 0),
    "craft_button": (3, "beret", BLUE, GOLD, 2),
    "craft_cabin": (0, "straw", HONEY, ORANGE, 0),
    "craft_vase": (1, "bloom", PINK, MILK, 2),
    "craft_spool": (5, "phones", MINT, MILK, 1),
    "craft_hoop": (4, "brim", LEAF, GOLD, 0),
    "craft_machine": (2, "bow", TEAL, GOLD, 0),
    "craft_wings": (1, "witch", PLUM, PINK, 0),

    "paper_pencils": (1, "beret", MINT, MILK, 0),
    "paper_clip": (0, "cap", BLUE, GOLD, 1),
    "paper_sharpener": (4, "sprout", LEAF, MINT, 2),
    "paper_eraser": (5, "knit", ROSE, PINK, 1),
    "paper_paints": (3, "bloom", GOLD, MILK, 0),
    "paper_ruler": (6, "band", TEAL, GOLD, 2),
    "paper_notebook": (2, "bow", PINK, LILAC, 0),
    "paper_tape": (4, "beret", NAVY, MINT, 1),
    "paper_stamp": (0, "rail", RED, MILK, 2),
    "paper_quill": (1, "crown", NAVY, LILAC, 0),

    "film_slate": (3, "cap", RED, NAVY, 0),
    "film_popcorn": (4, "chef", RED, GOLD, 2),
    "film_ticket": (0, "rail", TEAL, GOLD, 1),
    "film_reel": (5, "phones", PLUM, PINK, 2),
    "film_horn": (1, "brim", INK, RED, 0),
    "film_glasses": (6, "band", BLUE, RED, 1),
    "film_mask": (2, "bloom", RED, MILK, 0),
    "film_curtain": (3, "bow", ROSE, GOLD, 2),
    "film_spot": (4, "pilot", BLUE, HONEY, 1),
    "film_projector": (5, "crown", PLUM, GOLD, 0),
}


def stroke(d, color, width=5):
    return path(d, "none", color, width)


def tube(d, color, width):
    """Give a curved tube or wire a consistent dark outline."""
    return stroke(d, INK, width + 10) + stroke(d, color, width)


def pair(part):
    return part + '<g transform="scale(-1 1)">' + part + '</g>'


def prop(key):
    # A tilted prop can reach the lower lip on a waving pose. Leave room for the smile.
    drawing = _miniature(key)
    if key in ("band_drum", "band_shakers", "band_triangle", "craft_vase", "craft_spool",
               "paper_ruler", "film_popcorn", "film_reel", "film_ticket"):
        return place(drawing, y=10, size=.92)
    return drawing


def _miniature(key):
    if key == "band_guitar":
        return place(
            path("M-43-43C-102-82-119 58-52 56Q-32 55-22 41C-9 30 6 47 21 36"
                 "Q50 12 26-28C10-54-1-30-19-33Z", ORANGE)
            + oval(-32, -1, 24, 24, HONEY, COCOA, 4) + dot(-32, -1, 17, INK)
            + rect(2, -14, 85, 26, 5, COCOA)
            + rect(72, -22, 37, 41, 10, GOLD)
            + stroke("M15-10V9M34-10V9M53-10V9", HONEY, 4)
            + stroke("M-63-4H94M-63 3H94", MILK, 2)
            + rect(-69, -17, 9, 34, 4, TEAL, INK, 4), 0, -6, -21, .97)
    if key == "band_drum":
        return (rect(-76, -23, 152, 80, 17, RED)
                + stroke("M-68-3L-46 42L-22 0L0 42L22 0L46 42L68-3", HONEY, 8)
                + rect(-80, 39, 160, 20, 10, TEAL)
                + oval(0, -19, 80, 23, GOLD) + oval(0, -23, 71, 16, MILK, INK, 4)
                + pair(tube("M-94-68L-29-31", HONEY, 7) + dot(-27, -30, 13, ORANGE)))
    if key == "band_keys":
        return (rect(-97, -54, 194, 116, 15, PLUM)
                + rect(-84, -15, 168, 63, 7, MILK)
                + ''.join(stroke(f"M{x}-14V47", INK, 4) for x in range(-60, 61, 24))
                + ''.join(rect(x-7, -16, 14, 36, 3, NAVY, INK, 3) for x in (-60,-36,12,36,60))
                + ''.join(dot(x, -35, 7, c, INK, 3) for x, c in ((-73, RED),(-49, GOLD),(-25, MINT)))
                + rect(16, -43, 60, 15, 5, ICE, INK, 4))
    if key == "band_brass":
        return (tube("M-89-11H29Q60-11 60 18T26 47H-37Q-64 47-64 22T-37 0H41", GOLD, 15)
                + path("M27-20Q57-21 86-57V39Q57 8 27 5Z", GOLD)
                + oval(86, -9, 16, 48, ORANGE) + oval(87, -9, 7, 32, COCOA, COCOA)
                + rect(-100, -30, 16, 38, 6, MILK)
                + ''.join(rect(x, -36, 12, 58, 5, ORANGE, INK, 4)
                          + rect(x-5, -45, 22, 10, 4, MILK, INK, 4) for x in (-40,-16,8)))
    if key == "band_shakers":
        shaker = (rect(-11, 4, 22, 68, 10, HONEY)
                  + oval(0, -25, 39, 48, RED)
                  + path("M-39-35H39Q40-19 35-8H-35Q-40-19-39-35Z", MINT)
                  + stroke("M-31-30L-16-15L0-30L16-15L31-30", MILK, 5)
                  + stroke("M-18-50L-10-57", MILK, 6))
        return (place(shaker, -37, -4, -23) + place(shaker.replace(RED, GOLD), 37, -4, 23)
                + stroke("M-97 17L-86 9M97 17L86 9", COCOA, 6))
    if key == "band_record":
        return (dot(-11, -3, 65, NAVY)
                + stroke("M-64-5Q-62-40-30-53M-52-3Q-50-31-26-42M40 4Q33 36 6 46M26 1Q21 27 0 36", PEARL)
                + dot(-11, -3, 28, PINK) + dot(-11, -3, 8, HONEY)
                + tube("M81-48V7L50 35", MINT, 9)
                + place(rect(-18, -10, 36, 20, 5, GOLD), 51, 36, -37)
                + dot(81, -48, 15, MILK))
    if key == "band_mic":
        return (stroke("M-56 43C-47 84 0 35 41 50Q69 62 83 41", NAVY, 8)
                + place(path("M-79-13L13-26V26L-79 13Z", ROSE)
                        + rect(-84,-14,22,28,6,NAVY) + rect(-42,-9,23,16,6,GOLD,INK,3)
                        + dot(36, 0, 41, PEARL)
                        + stroke("M35-25H56M32-9H65M33 9H65M36 25H56", NAVY, 5)
                        + rect(6, -37, 17, 74, 7, LILAC), -2,-4,-34)
                + place(star(GOLD), -54, -41, 15, .62))
    if key == "band_accordion":
        return (rect(-62,-38,124,79,7,HONEY)
                + ''.join(path(f"M{x}-42l11 7v71l-11 7Z", ORANGE, INK, 4) for x in range(-54,50,18))
                + pair(rect(-96,-53,45,108,12,TEAL))
                + rect(-87,-41,28,84,5,MILK,INK,4)
                + stroke("M-86-25H-72M-86-9H-72M-86 19H-72M-86 32H-72", INK, 7)
                + ''.join(dot(73,y,7,MILK,INK,3) for y in (-25,0,25)))
    if key == "band_triangle":
        return (tube("M-10-46L-72 42Q-78 52-61 52H58Q71 52 63 39L0-56", PEARL, 11)
                + oval(-3,-60,14,12,GOLD,INK,4)
                + tube("M14 18L95-52", MINT, 9) + dot(13,18,13,GOLD)
                + stroke("M-90-37L-66-27M-62-61L-48-42", ORANGE, 8))
    if key == "band_lyre":
        arm = (path("M-25 51Q-36 3-64-22C-126-70-42-94-31-53Q-28-29-48-30"
                    "Q-57-32-51-44Q-70-43-51-28Q-10-1-7 47Z", GOLD)
               + dot(-47, -52, 9, PINK, INK, 4))
        return (''.join(stroke(f"M{x}-23V45", PLUM, 4) for x in (-33,-16,0,16,33))
                + rect(-64, -35, 128, 12, 6, ORANGE, INK, 4) + pair(arm)
                + rect(-52, 32, 104, 28, 12, ORANGE) + place(star(GOLD), 0, 27, 0, .79)
                + place(star(ICE), 91, -8, 8, .52))

    if key == "craft_yarn":
        return (stroke("M35 32C36 76 73 57 92 34", ROSE, 10)
                + pair(tube("M-68-60L-15-11", HONEY, 7) + dot(-69,-59,11,TEAL))
                + dot(0,4,61,PINK)
                + stroke("M-49-30Q8-20 33 53M-60-13Q-4-5 13 62M-60 4Q-25 11-9 62"
                         "M-1-15Q15-33 47-32M15-1Q31-19 57-13M24 15Q37 0 60 5"
                         "M-33-45Q-10-43 12-25", ROSE, 5))
    if key == "craft_shears":
        return (path("M-17 15Q50-61 95-55Q85-19 8 24Z", PEARL)
                + path("M17 15Q-50-61-95-55Q-85-19-8 24Z", ICE)
                + pair(tube("M-39 28L3 8", ORANGE, 12)
                       + oval(-54,35,33,25,GOLD) + oval(-54,35,17,11,MILK,INK,4))
                + dot(0,11,15,ORANGE) + dot(0,10,5,MILK,"none"))
    if key == "craft_lamb":
        return (pair(oval(-36,47,12,17,COCOA)
                     + place(oval(0,0,30,15,HONEY),-72,-7,-33))
                + path("M0-62Q30-84 41-54Q74-54 70-23Q104-6 76 20Q82 50 48 49"
                       "Q36 73 0 53Q-36 73-48 49Q-82 50-76 20Q-104-6-70-23"
                       "Q-74-54-41-54Q-30-84 0-62Z", MILK)
                + oval(0,3,49,41,HONEY)
                + path("M-45-19Q-54-44-19-41Q-4-65 16-42Q56-48 44-18Q37-3 13-17"
                       "Q-4-2-15-18Q-37-6-45-19Z", MILK,INK,4)
                + pair(dot(-25,2,5,INK,"none") + oval(-33,15,8,5,PINK,"none"))
                + stroke("M-8 13L0 20L8 13M0 20V26", INK, 4))
    if key == "craft_button":
        def button(color, holes):
            return (dot(0,0,42,color) + dot(0,0,32,"none",INK,3)
                    + ''.join(dot(x,y,5,INK,"none") for x,y in holes))
        four = button(TEAL, ((-9,-9),(9,-9),(-9,9),(9,9)))
        two = button(GOLD, ((-10,0),(10,0)))
        return (place(four,-51,0,-15) + place(two,29,-24,16)
                + place(four.replace(TEAL, PINK)+stroke("M-9-9L9 9M9-9L-9 9", MILK,5),
                        5,21,24,1.02))
    if key == "craft_cabin":
        return (path("M-62 56V-16L0-60L62-16V56Z", HONEY)
                + stroke("M-60 0H59M-60 18H59M-60 36H59",COCOA,4)
                + rect(23,-55,23,47,4,ORANGE)
                + path("M-83-13L0-72L83-13L73 1L0-49L-73 1Z",RED)
                + path("M-45 55V22A18 18 0 0 1-9 22V55Z",TEAL)
                + dot(-20,33,4,GOLD,"none")
                + rect(9,3,39,33,4,ICE,INK,4)
                + stroke("M29 4V35M10 20H47",INK,4) + rect(-81,52,162,11,5,COCOA,INK,4))
    if key == "craft_vase":
        return (stroke("M4-16Q12-45 63-52M-8-20L-48-53", TEAL, 8)
                + place(leaf(),19,-34,72,.81) + place(flower(ROSE),-49,-46,27,.75)
                + place(flower(GOLD),63,-51,0,.6)
                + path("M-34-24C-29-4-91 8-56 47Q-42 68 0 62Q42 68 56 47"
                       "C91 8 29-4 34-24Z", ICE)
                + rect(-44,-35,88,17,8,MILK,INK,5)
                + stroke("M-58 13Q0-2 58 13M-54 42Q0 27 54 42",TEAL,6)
                + place(flower(MILK),1,22,0,.52))
    if key == "craft_spool":
        return (stroke("M21 29Q65 38 76 18T104 17", PLUM, 7)
                + place(rect(-45,-48,90,96,6,LILAC)
                        + stroke("M-44-32L45-15M-44-13L45 5M-43 7L45 25M-43 27L35 43",PLUM)
                        + stroke("M-42 26L43-21",MILK,6)
                        + rect(-58,-61,116,18,6,HONEY) + rect(-58,43,116,18,6,HONEY),
                        -17,-2,15,.95)
                + place(stroke("M0-44V54", NAVY,6) + oval(0,-44,7,14,MILK,NAVY,4),
                        65,-9,18))
    if key == "craft_hoop":
        return (rect(-19,-73,38,25,6,GOLD)
                + dot(0,1,63,HONEY) + dot(0,1,50,MILK,INK,4)
                + stroke("M0-10V39",TEAL) + place(leaf(),1,33,12,.63) + place(leaf(),1,36,73,.67)
                + place(flower(ROSE),0,-13,9,.72)
                + stroke("M52 9Q91 14 84 44", ROSE, 5)
                + place(rect(-3,-33,6,70,3,PEARL,INK,3)
                        + oval(0,-33,6,11,MILK,NAVY,4),78,3,22))
    if key == "craft_machine":
        return (dot(77,-10,25,PEARL)
                + rect(24,-63,28,31,4,PINK) + rect(17,-68,42,9,3,HONEY,INK,4)
                + path("M-76-44H48Q74-44 74-14V45H4V7Q4-9-16-9H-34V10H-77Z", MINT)
                + dot(40,-8,19,MILK) + stroke("M40-18V-6",RED,6)
                + stroke("M-57 10V38M-69 34H-45",NAVY)
                + path("M-86 32H-26L-7 44H-93Z",PINK) + rect(-95,39,190,21,8,TEAL)
                + place(heart(MILK),-56,-19,0,.37))
    if key == "craft_wings":
        wing = (path("M-2 10C-112 0-119-110-44-61Q-11-39-2 10Z", LILAC)
                + path("M-4 9Q-92-20-70 39Q-36 94-4 9Z", MINT)
                + path("M-57-60L-37-22L-68-15Q-111-83-57-60Z", PINK,INK,4)
                + place(star(GOLD),-43,27,14,.46)
                + stroke("M-5-1Q-1-29-22-44",INK,5) + dot(-22,-44,6,HONEY,INK,3))
        return (pair(wing) + oval(0,19,11,33,ORANGE)
                + place(heart(GOLD),0,-4,0,.55))

    if key == "paper_pencils":
        def pencil(x, y, angle, color):
            return place(path("M-18-24L0-72L18-24",HONEY)
                         + path("M-8-50L0-72L8-50Z",color,INK,3)
                         + rect(-18,-25,36,83,4,color)
                         + stroke("M-7-13V29",MILK,5)
                         + rect(-18,39,36,18,4,MILK,INK,4),x,y,angle,.95)
        return pencil(-43,5,-20,PINK) + pencil(43,7,20,BLUE) + pencil(0,-1,0,GOLD)
    if key == "paper_clip":
        return (place(rect(-73,-44,146,94,8,HONEY)
                      + stroke("M-55-21H48M-55-2H31M-55 17H45",MILK,7),0,6,-8)
                + place(tube("M-46-32H45A33 33 0 0 1 45 34H-59A23 23 0 0 1-59-12"
                             "H40A12 12 0 0 1 40 12H-41", MINT,10),1,-6,-24)
                + place(star(GOLD),-66,-37,-9,.64))
    if key == "paper_sharpener":
        return (path("M-81-36L-45-62H68L36-36Z", HONEY)
                + path("M36-36L68-62V23L36 54Z", ORANGE)
                + rect(-81,-36,117,91,11,GOLD)
                + dot(-31,9,32,HONEY) + dot(-31,9,21,NAVY)
                + path("M-44-44L-31-55H26L13-44Z", PEARL, INK,4)
                + stroke("M56-27V14",MILK,6)
                + path("M47 51Q92 10 104 34Q113 65 61 61Z",PINK,INK,4)
                + stroke("M82 55L84 36",ROSE,4))
    if key == "paper_eraser":
        return (place(rect(-80,-41,160,82,15,MILK)
                      + rect(-19,-43,82,86,4,BLUE)
                      + rect(42,-43,20,86,4,NAVY,INK,4)
                      + place(heart(PINK),13,-2,0,.55)
                      + stroke("M-63-20H-46",HONEY,6), 0, -7, -16)
                + stroke("M-39 56L-23 49M2 45L11 53M37 42L50 41",COCOA,6))
    if key == "paper_paints":
        return (rect(-92,-49,184,110,22,MINT)
                + rect(-82,-38,164,88,15,MILK,INK,4)
                + ''.join(dot(-58+39*(i%4),-15+41*(i//4),15,c,INK,3)
                          for i,c in enumerate((RED,ORANGE,GOLD,LEAF,MINT,BLUE,LILAC,ROSE)))
                + place(rect(-58,-6,139,12,6,HONEY,INK,4)
                        + path("M-58-6Q-72-23-97 0Q-72 23-58 6Z",NAVY,INK,4)
                        + rect(-60,-9,20,18,5,PEARL,INK,4),11,-51,-9))
    if key == "paper_ruler":
        return (place(rect(-101,-29,202,62,8,GOLD) + dot(-81,10,8,MILK,INK,4)
                      + ''.join(stroke(f"M{x}-28v{22 if i%3==0 else 12}",INK,4)
                                for i,x in enumerate(range(-77,87,13)))
                      + stroke("M-52 15H82",HONEY,6),0,0,-16)
                + place(star(MINT),-50,-44,-20,.72))
    if key == "paper_notebook":
        return (rect(-67,-61,137,124,11,ROSE)
                + rect(-66,-54,131,108,9,MILK)
                + rect(-66,-60,131,105,8,PINK)
                + path("M30 23H50V62L40 53L30 62Z",GOLD,INK,4)
                + rect(-35,-32,75,50,6,MILK,INK,4)
                + place(heart(RED),3,-7,0,.51)
                + ''.join(rect(-77,y,28,10,5,PEARL,INK,4) for y in (-45,-20,5,30)))
    if key == "paper_tape":
        return (path("M-42 55H100L86 40L99 16H-14Z",MINT)
                + path("M-75 22Q-99-51-33-64Q28-78 47-16Q66 55-13 55Z",TEAL)
                + dot(-30,-3,59,ICE) + dot(-30,-3,28,MILK)
                + ''.join(place(flower(c),x,y,0,.33)
                          for c,x,y in ((PINK,-30,-47),(MILK,-73,-3),(PINK,-30,40),
                                        (MILK,14,-3),(HONEY,57,34))))
    if key == "paper_stamp":
        pad = (oval(0,5,16,12,RED,"none")
               + ''.join(dot(x,y,6,RED,"none") for x,y in ((-18,-6),(-6,-16),(7,-16),(18,-6))))
        return (rect(-85,27,170,33,9,ROSE)
                + rect(-72,16,144,26,9,HONEY)
                + path("M-22 17Q-15-4-36-25C-66-92 66-92 36-25Q15-4 22 17Z",ORANGE)
                + oval(0,-36,36,28,MILK,INK,5) + place(pad,0,-32))
    if key == "paper_quill":
        return (rect(-76,-18,99,77,20,PLUM)
                + rect(-63,-36,72,23,8,NAVY)
                + path("M-35-5Q-20-27 0-44C-2-82 51-79 85-73Q83-50 63-39"
                       "L78-40Q56-8 19-15L29-7Q7 1-16-15Z",LILAC)
                + stroke("M-36-16L57-59",HONEY,6)
                + place(star(GOLD),-27,21,0,.58)
                + place(star(MILK),65,22,9,.59))

    if key == "film_slate":
        stripes = ''.join(path(f"M{x} 1l-13 22h21l13-22Z",MILK,"none")
                          for x in (-56,-16,24,60))
        return (rect(-85,-24,170,84,8,NAVY)
                + stroke("M-64 14H64M-64 36H64M-19 15V36M31 15V36",MILK,4)
                + place(rect(-85,0,170,24,5,INK) + stripes,0,-27)
                + place(rect(0,0,169,24,5,INK) + place(stripes,82,0)
                        + dot(9,12,5,GOLD,"none"), -86,-50,-9))
    if key == "film_popcorn":
        colors = (MILK,HONEY,GOLD,MILK)
        return (''.join(place(flower(colors[i%4]),x,y,i*11,.56)
                        for i,(x,y) in enumerate(((-42,-43),(-8,-52),(35,-43),(-61,-22),
                                                 (54,-23),(19,-26),(-25,-22))))
                + path("M-70-22H70L54 60H-54Z",MILK)
                + path("M-56-20L-44 57H-25L-30-20ZM-11-20V57H11V-20ZM30-20L25 57H44L56-20Z",
                       RED,"none")
                + rect(-76,-30,152,15,6,RED,INK,5) + place(star(GOLD),0,18,0,.77))
    if key == "film_ticket":
        return place(path("M-89-50H89V-17C68-17 68 17 89 17V50H-89V17C-68 17-68-17-89-17Z",HONEY)
                     + path("M38-50H89V-17C68-17 68 17 89 17V50H38",PINK)
                     + stroke("M38-44V-31M38-17V-4M38 8V21M38 34V46", INK,5)
                     + stroke("M59-32H70M59 32H70M-62-35H17M-62 35H17",ROSE,5)
                     + place(star(RED),-23,-1,8,.74),0,0,-9)
    if key == "film_reel":
        return (path("M-27 41Q51-8 87 9L101 53Q52 32-16 64Z",NAVY)
                + ''.join(place(rect(-11,-10,22,20,3,PEARL,INK,3),x,24,a)
                          for x,a in ((37,-11),(66,4)))
                + dot(-19,-3,65,PEARL) + dot(-19,-3,11,GOLD)
                + ''.join(place(dot(0,-39,14,NAVY,INK,4),-19,-3,72*i) for i in range(5)))
    if key == "film_horn":
        return (path("M-65 8L-44 60H-10L-28 5Z", MINT)
                + rect(-91,-23,41,37,10,NAVY)
                + path("M-66-28L52-58V42L-66 19Z",MILK)
                + path("M-66-28L-25-38V27L-66 19Z",RED)
                + oval(52,-8,19,54,RED) + oval(52,-8,9,35,NAVY,INK,4)
                + stroke("M83-34L98-48M87-8H105M83 18L99 29", ORANGE,7))
    if key == "film_glasses":
        return (pair(stroke("M-84-11L-43-54H-21", NAVY,13))
                + path("M-96-35H96L87 32Q83 43 69 43H26Q11 42 9 25Q0 5-9 25"
                       "Q-11 42-26 43H-69Q-83 43-87 32Z", MILK)
                + rect(-80,-20,62,48,12,RED,INK,4) + rect(18,-20,62,48,12,BLUE,INK,4)
                + stroke("M-62 12L-46-6M37 12L53-6", MILK,6))
    if key == "film_mask":
        return (path("M-82-6L-80-65L-33-38Q0-49 33-38L80-65L82-6Q81 33 0 63Q-81 33-82-6Z",MILK)
                + pair(path("M-68-45L-44-31L-69-19Z",RED,"none")
                       + path("M-62-9Q-31-11-15 14Q-49 17-62-9Z",NAVY,INK,4)
                       + stroke("M-61 12L-49 20M-44 25L-33 29",RED,5))
                + path("M-9 24H9L0 33Z",INK) + place(flower(RED),0,-16,0,.42))
    if key == "film_curtain":
        return (rect(-80,-45,160,101,4,PLUM) + place(star(GOLD),0,12,0,.81)
                + pair(path("M-84-38H-21Q-21-5-60 16L-33 57Q-62 68-88 54L-74 16Z",RED)
                       + stroke("M-47-37Q-39-19-65 14L-59 53", ROSE,7)
                       + rect(-83,9,32,13,5,GOLD,INK,4))
                + path("M-86-50H86Q68-2 33-29Q0 4-33-29Q-68-2-86-50Z",PINK)
                + rect(-95,-64,190,15,6,GOLD,INK,5))
    if key == "film_spot":
        return (rect(-69,44,95,18,7,TEAL) + rect(-36,6,22,40,6,PEARL)
                + place(rect(-84,-32,90,64,14,NAVY)
                        + stroke("M-69-16V15M-55-16V15",ICE,5)
                        + path("M-7-28L38-45V45L-7 28Z",TEAL)
                        + oval(39,0,17,45,GOLD) + oval(41,0,9,33,MILK,"none")
                        + dot(-26,6,14,ORANGE),-2,-5,-21)
                + stroke("M65-61L76-73M76-35L98-43M81-9H102", ORANGE,8))
    if key == "film_projector":
        reel = (dot(0,0,31,GOLD) + dot(0,0,6,INK,"none")
                + ''.join(place(dot(0,-18,6,NAVY,"none"),angle=i*90) for i in range(4)))
        return (place(reel,-52,-41) + place(reel,13,-41)
                + path("M27 8L78-9V48L27 31Z",ORANGE)
                + rect(68,-13,17,65,8,GOLD)
                + rect(-86,-12,132,68,12,PLUM)
                + rect(-70,3,51,34,5,LILAC,INK,4)
                + stroke("M-59 14H-30M-59 26H-30",PLUM,5)
                + place(star(GOLD),13,21,4,.61)
                + place(star(MILK),93,-45,21,.42))
    raise KeyError(key)
