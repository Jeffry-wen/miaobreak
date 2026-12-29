# MiaoBreak · Jeffry＆Lumos
"""Miniatures for the bakery, ice shop, night market and toy loft."""
from costumes import (BLUE, COCOA, GOLD, INK, LEAF, LILAC, MILK, MINT, NAVY,
                      ORANGE, PINK, RED, dot, heart, leaf, oval, path, place,
                      rect, star)

CRUMB, CRUST, TOAST = "#ffe299", "#ed9946", "#c56b34"
CHERRY, VANILLA, MELON = "#df3f59", "#ffecbf", "#b8df72"
ICE, PEACH, GRAPE = "#c4f5f6", "#ffb09a", "#7352a5"

outfits = {
    "bake_croissant": (3, "chef", RED, MILK, 0),
    "bake_toast": (1, "knit", ORANGE, CRUMB, 1),
    "bake_pretzel": (0, "brim", COCOA, MELON, 2),
    "bake_baguette": (2, "beret", NAVY, RED, 0),
    "bake_donut": (6, "bow", PINK, LILAC, 1),
    "bake_roll": (5, "bloom", MILK, CHERRY, 2),
    "bake_sandwich": (4, "cap", LEAF, GOLD, 0),
    "bake_cookie": (3, "phones", COCOA, CRUMB, 2),
    "bake_pie": (0, "chef", MELON, PINK, 1),
    "bake_castle": (1, "crown", CHERRY, GOLD, 0),
    "ice_berry": (4, "knit", PINK, CHERRY, 1),
    "ice_lime": (2, "cap", LEAF, MINT, 0),
    "ice_pineapple": (0, "straw", GOLD, LEAF, 2),
    "ice_kiwi": (6, "sprout", LEAF, CRUMB, 0),
    "ice_cherry": (1, "bow", CHERRY, MINT, 1),
    "ice_cone": (3, "chef", PEACH, MELON, 2),
    "ice_coconut": (4, "brim", VANILLA, MINT, 0),
    "ice_blueberry": (5, "beret", GRAPE, BLUE, 1),
    "ice_orange": (1, "band", ORANGE, ICE, 2),
    "ice_rainbow": (5, "moon", BLUE, PINK, 0),
    "market_haw": (2, "knit", RED, GOLD, 0),
    "market_bun": (0, "chef", MINT, MILK, 1),
    "market_squid": (3, "band", NAVY, RED, 2),
    "market_tako": (4, "beret", RED, COCOA, 0),
    "market_fish": (1, "bloom", ORANGE, MILK, 1),
    "market_floss": (5, "bow", BLUE, PINK, 2),
    "market_lantern": (6, "straw", CRUMB, CHERRY, 0),
    "market_yam": (0, "brim", GRAPE, GOLD, 2),
    "market_bubbles": (2, "cap", MINT, ICE, 1),
    "market_lion": (3, "dragon", RED, GOLD, 0),
    "toy_bear": (4, "knit", LILAC, PEACH, 0),
    "toy_duck": (1, "mask", BLUE, GOLD, 1),
    "toy_blocks": (6, "cap", BLUE, RED, 0),
    "toy_kite": (0, "band", MINT, RED, 2),
    "toy_yoyo": (3, "phones", RED, BLUE, 1),
    "toy_boat": (2, "pilot", BLUE, MILK, 0),
    "toy_jack": (5, "witch", GRAPE, MELON, 2),
    "toy_puzzle": (6, "bow", MELON, BLUE, 1),
    "toy_robot": (0, "rail", NAVY, GOLD, 0),
    "toy_carousel": (4, "crown", GRAPE, MINT, 0),
}


def shine(x, y, size=1):
    return place(path("M-7 4Q-5-5 6-6", "none", MILK, 6), x, y, 0, size)


def citrus(rind, flesh):
    wedge = path("M-10-40Q0-44 10-40L0-8Z", flesh, "none")
    return (dot(0, 0, 56, rind) + dot(0, 0, 46, MILK, "none")
            + ''.join(place(wedge, angle=30*i) for i in range(12)))


def prop(key):
    # Leave a little extra space at the chin for taller props in waving poses.
    piece = _miniature(key)
    if key in {"bake_toast", "bake_pretzel", "bake_roll", "ice_berry", "ice_pineapple",
               "ice_cone", "ice_blueberry", "ice_orange", "market_fish", "market_floss",
               "market_bubbles", "toy_duck", "toy_puzzle"}:
        return place(piece, y=10, size=.93)
    return piece


def _miniature(key):
    if key == "bake_croissant":
        half = (path("M-29-48Q-98-49-101 41Q-85 61-21 15Z", CRUST)
                + path("M-40-51Q-81-45-91-2Q-71-1-47 29Q-13 19-9-15Z", ORANGE)
                + path("M-70-25L-58-34", "none", CRUMB, 8))
        return (half + '<g transform="scale(-1 1)">' + half + '</g>'
                + path("M-46-48Q-61-10-29 18Q1 11 29 18Q61-10 46-48Q0-72-46-48Z", CRUST)
                + path("M-26-33Q-4-44 26-34", "none", CRUMB, 10)
                + place(heart(CHERRY), 0, 44, 0, .58))
    if key == "bake_toast":
        return (path("M-67-6C-129-61-37-93 0-66C37-93 129-61 67-6V44Q67 63 47 63H-47Q-67 63-67 44Z", CRUST)
                + path("M-53-15C-101-52-32-72 0-50C32-72 101-52 53-15V46H-53Z", VANILLA, TOAST, 4)
                + ''.join(oval(x,y,9,12,COCOA,"none") for x,y in ((-33,-12),(-12,-29),(12,-29),(33,-12)))
                + path("M-24 24C-39 10-16 6-12-3Q0-18 12-3C16 6 39 10 24 24Q20 31 0 26Q-20 31-24 24Z", COCOA, "none"))
    if key == "bake_pretzel":
        knot = "M43 26C-47-143-171-7-30 35Q0 49 30 35C171-7 47-143-43 26"
        return (path(knot,"none",INK,42) + path(knot,"none",CRUST,30)
                + path("M-10-20L10 9","none",INK,41) + path("M-19-31L31 23","none",CRUST,30)
                + path("M-71-16l2 4M-47-40l4-1M-16-20l3 4M19 3l3 5M59-37l6 5M69 9l-4 4M-6 42h7",
                       "none",MILK,7))
    if key == "bake_baguette":
        return place(rect(-108,-37,216,74,37,CRUST)
                     + path("M-62-16l20 33M-21-16l20 33M20-16l20 33M61-16l16 26","none",TOAST,16)
                     + path("M-62-18l16 27M-21-18l16 27M20-18l16 27M61-18l12 19","none",CRUMB,10),
                     0,-5,-19)
    if key == "bake_donut":
        return (oval(0,6,80,54,CRUST) + oval(0,-10,80,53,PINK)
                + path("M-75 2Q-57 31-44 25Q-23 19-19 34Q-11 53 0 38Q9 23 25 28Q46 42 63 18",
                       "none",CHERRY,6) + oval(0,-11,29,19,COCOA)
                + oval(0,-7,22,12,MILK,"none")
                + path("M-59-13l8-8M37 4l6 7M-18-46l11 3","none",MILK,8)
                + path("M-41 7l10 4M27-38l-8 6M54-17l7 4","none",GOLD,8))
    if key == "bake_roll":
        return (path("M-25-46L34-48C115-42 109 54 45 56H-23Z",CRUMB)
                + oval(-25,4,57,53,VANILLA) + path("M-27 2C-45-22 8-19-2 10C-17 57-87 17-55-20Q-31-46 3-21",
                                                   "none",PINK,11)
                + path("M2-46Q-14-60 5-61Q15-81 29-65Q56-60 42-46Z",MILK)
                + path("M20-58C20-81 63-83 59-56Q48-22 20-58Z",CHERRY)
                + path("M37-74l8 5 9-5","none",LEAF,7) + shine(32,-60,.5))
    if key == "bake_sandwich":
        return (rect(-87,29,174,29,13,CRUST)
                + path("M-91 13Q-105 39-67 30Q-49 53-24 30Q0 54 25 28Q62 53 70 29Q110 44 91 12Z",MELON)
                + rect(-84,-1,168,23,11,RED)
                + path("M-94-5L-50 26L-24 1L25 29L67 4H88L61-24H-29Z",GOLD)
                + path("M-87-3Q-94-9-85-15L-7-64Q0-69 8-64L85-15Q98-4 84-3Z",CRUMB)
                + path("M-40-25L0-49L24-34","none",MILK,8))
    if key == "bake_cookie":
        return (place(dot(0,0,57,CRUST)+
                      ''.join(dot(x,y,9,INK,"none") for x,y in ((-33,5),(0,-21),(21,24),(-12,29),(30,-13))),
                      -37,-7,-17)
                + path("M91-5A55 55 0 1 1 37-52Q33-29 55-30Q54-3 91-5Z",CRUMB)
                + ''.join(dot(x,y,r,COCOA,"none") for x,y,r in ((11,-16,8),(48,6,10),(23,32,9),(70,26,6)))
                + dot(79,-41,8,CRUST,INK,4) + dot(98,-25,5,COCOA,"none"))
    if key == "bake_pie":
        return (path("M-93-9H93L69 53H-69Z",BLUE)
                + path("M-48 19L-44 39M-16 20L-14 39M16 20L14 39M48 19L44 39","none",ICE,7)
                + oval(0,-12,96,41,CRUMB) + oval(0,-13,79,28,CHERRY,COCOA,4)
                + path("M-70-25L-34 9M-39-35L7 12M1-37L43 6M39-33L70-5"
                       "M70-25L34 9M39-35L-7 12M-1-37L-43 6M-39-33L-70-5","none",CRUST,10)
                + path("M-38-60Q-46-65-34-74M3-63Q-5-68 7-77M42-57Q34-62 46-71","none",MILK,7))
    if key == "bake_castle":
        tower = (rect(-25,-33,50,89,12,CRUST) + path("M-29-27L0-68L29-27Z",CHERRY)
                 + rect(-8,-12,16,27,8,VANILLA,INK,4))
        return (place(tower,-64,0)+place(tower,64,0)
                + rect(-44,-26,88,86,8,CRUMB) + path("M-45-16Q-78-67 0-58Q78-67 45-16Z",CRUST)
                + path("M-22-42l9 13M4-42l9 13","none",VANILLA,8)
                + path("M-19 60V29A19 19 0 0 1 19 29V60Z",COCOA)
                + place(star(GOLD),0,-4,0,.56) + dot(7,39,4,GOLD,"none"))

    if key == "ice_berry":
        pop = (rect(-10,25,20,36,9,CRUMB,INK,5)
               + path("M-39 21V-27A39 39 0 0 1 39-27V21Q39 34 27 34H-27Q-39 34-39 21Z",CHERRY)
               + path("M-35-19H35V10H-35Z",PINK,"none")
               + path("M-35 4Q-28-6-14 7Q-7 16 5 4Q14-6 23 3L35 7V17H-35Z",MILK,"none")
               + shine(-17,-42,1.3))
        return place(pop,-37,0,-18) + place(pop,33,0,17,.88)
    if key == "ice_lime":
        cube = (rect(-35,-34,70,68,16,ICE)
                + path("M-25-6L-25 11Q-25 24-14 24H14Q25 24 25 11V-5Q2 12-25-6",BLUE,"none")
                + shine(-17,-16,.86))
        return (place(cube,-53,-23,-21,.84) + place(citrus(LEAF,MELON),14,-9,19)
                + place(cube,-33,23,-11,.93) + place(cube,56,26,15,.8))
    if key == "ice_pineapple":
        return (path("M-47-17L-65-64H-91","none",INK,15) + path("M-47-17L-65-64H-91","none",MINT,6)
                + place(path("M0-45V9","none",INK,6)
                        + path("M-53-28Q-28-60 0-58Q33-57 53-28L26-32L0-25L-24-32Z",PINK)
                        + path("M-22-35L0-56L20-35","none",MILK,5),43,-10,14)
                + path("M-70-24Q-91 52-25 58H25Q91 52 70-24Z",GOLD)
                + path("M-62-6L-15 43M-26-5L19 43M12-6L49 33M50-6L64 8"
                       "M62-6L15 43M26-5L-19 43M-12-6L-49 33M-50-6L-64 8","none",TOAST,5)
                + oval(0,-23,70,16,VANILLA) + place(leaf(),-2,-22,6,.89)+place(leaf(),3,-21,77,.66))
    if key == "ice_kiwi":
        return (rect(-65,11,130,26,12,CRUMB,INK,5)
                + oval(-35,-2,58,56,COCOA) + oval(-35,-2,48,46,MELON,CRUMB,4)
                + oval(-35,-2,14,18,VANILLA,"none")
                + ''.join(place(oval(0,-29,3.5,7,INK,"none"),-35,-2,i*24) for i in range(15))
                + path("M20-5A45 45 0 0 1 99-40L51 50Q26 43 20-5Z",MELON)
                + path("M24-2Q66 8 82-42L51 45Q29 31 24-2Z",LEAF,"none")
                + path("M48-12l5 4M57-26l5 4M40 3l5 4","none",INK,6))
    if key == "ice_cherry":
        return (path("M-44 10Q-2-12 17-62Q23-19 46-6","none",INK,8)
                + place(leaf(),16,-58,118,1.12)
                + rect(-21,-73,53,19,9,MINT,INK,5)
                + dot(-44,16,43,CHERRY) + dot(43,12,44,RED)
                + shine(-62,1,1.32)+shine(26,-4,1.42)
                + oval(-30,38,8,4,PINK,"none")+oval(58,34,8,4,PEACH,"none"))
    if key == "ice_cone":
        return (path("M-49-10L-10 56Q0 67 10 56L49-10Z",CRUMB)
                + path("M-26 4L8 43M-3 1L21 24M26 4L-8 43M3 1L-21 24","none",CRUST,5)
                + path("M-56-18Q-65-61-10-63Q46-79 54-21Q73-7 53 2Q41 8 21 0Q0 20-18-1Q-57 15-56-18Z",PEACH)
                + path("M-45-16Q-14 2 42-26","none",PINK,7)
                + shine(-30,-39,1.1) + place(leaf(),23,-59,106,.89)
                + place(heart(CHERRY),-59,-53,-21,.54))
    if key == "ice_coconut":
        return (path("M35-25L54-68H85","none",INK,16)+path("M35-25L54-68H85","none",ORANGE,7)
                + path("M-89-17Q-88 60 0 61Q88 60 89-17Z",COCOA) + oval(0,-18,89,30,VANILLA)
                + oval(0,-18,64,18,ICE,TOAST,4)
                + path("M-61 12L-50 25M-34 26L-30 39M0 23V43M35 24L29 37M58 13L50 24","none",CRUST,5)
                + place(citrus(LEAF,MELON),-54,-38,-12,.67)
                + path("M36-19L45-44","none",ORANGE,7))
    if key == "ice_blueberry":
        return (rect(-81,-36,162,87,39,LILAC)
                + rect(-80,-7,160,29,12,MILK)
                + path("M-65 5H-36M-14 5H18M39 5H66","none",PINK,6)
                + dot(-14,-41,28,GRAPE)+dot(27,-41,26,NAVY)
                + place(star(LILAC),28,-44,9,.36)+shine(-24,-50,.84)
                + place(leaf(),4,-44,-3,.8)
                + path("M-54 37h10M-27 37h8M9 37h33","none","#e0c9fa",5))
    if key == "ice_orange":
        return (path("M-81 1Q-97-24-61-35Q-41-71-22-51Q-1-83 28-49Q70-62 70-32Q99-24 81 2Z",MILK)
                + path("M-76-17Q-52-34-40-14Q-28-4-11-24Q8-43 16-21Q28-2 42-20Q54-38 76-20",
                       "none",ORANGE,13)
                + place(citrus(ORANGE,GOLD),47,-43,5,.54)
                + path("M-95-1H95Q77 64 0 59Q-77 64-95-1Z",MINT)
                + path("M-68 14Q0 33 68 14","none",ICE,7)
                + rect(-36,48,72,13,6,BLUE,INK,4))
    if key == "ice_rainbow":
        return (path("M-62-3A62 62 0 0 1 62-3","none",INK,37)
                + ''.join(path(f"M-{r}-3A{r} {r} 0 0 1 {r}-3","none",c,11)
                          for r,c in ((72,PINK),(62,GOLD),(52,MINT)))
                + dot(-54,-6,31,LILAC)+dot(54,-6,31,BLUE)+dot(0,-12,34,PEACH)
                + place(star(GOLD),0,-25,7,.7)
                + path("M-86 5H86Q76 32 10 39V47L31 55Q38 63 24 63H-24Q-38 63-31 55L-10 47V39Q-76 32-86 5Z",ICE)
                + rect(-93,0,186,12,6,MILK,INK,4))

    if key == "market_haw":
        return (path("M-87 58L90-69","none",INK,13)+path("M-87 58L90-69","none",CRUMB,5)
                + ''.join(dot(x,y,26,c)+shine(x-10,y-10,.84)
                          for x,y,c in ((-52,33,CHERRY),(-15,5,RED),(22,-21,CHERRY),(59,-48,RED)))
                + place(star(GOLD),-69,-26,10,.48))
    if key == "market_bun":
        return (path("M-89-5H89V44Q0 76-89 44Z",CRUST)
                + path("M-89 16Q0 45 89 16","none",COCOA,5)
                + path("M-52 20V47M0 30V54M52 20V47","none",TOAST,5)
                + oval(0,-9,91,25,CRUMB)
                + path("M-58-13Q-62-40-25-54Q-12-76-3-61Q13-80 23-54Q62-39 58-13Q58 16 0 10Q-55 15-58-13Z",
                       MILK)
                + path("M-34-27Q-22-46-4-53Q17-42 20-29M-9-20L-4-53","none",CRUST,5)
                + path("M-72-38Q-85-49-74-60M65-43Q52-56 65-72","none",MILK,7))
    if key == "market_squid":
        tentacles = "M-27 25Q-27 66-65 48M0 25V58M27 25Q34 66 73 43"
        return (path(tentacles,"none",INK,21) + path(tentacles,"none",PEACH,10)
                + path("M-55-11Q-100-14-69-36L-10-72Q0-77 10-72L69-36Q100-14 55-11Z",PINK)
                + rect(-55,-46,110,82,36,PEACH)
                + path("M-29-25H29","none",MILK,6)
                + dot(-26,-3,7,INK)+dot(26,-3,7,INK)
                + path("M-7 4Q0 19 7 4","none",INK,5)
                + oval(-39,9,9,5,PINK,"none")+oval(39,9,9,5,PINK,"none"))
    if key == "market_tako":
        ball = (dot(0,0,36,CRUST)+path("M-32-7Q-17-2-16 6Q-5 20 3 2Q5-9 33-12A35 35 0 0 0-32-7Z",
                                        COCOA,INK,4)
                + path("M-20-16L14-25M-5-6L26-14","none",MILK,6)
                + path("M-12-24l-3-5M3-18l8-3","none",LEAF,5))
        return (path("M55-16L87-71","none",INK,7)
                + place(ball,-58,-4)+place(ball,58,-4)+place(ball,0,-13)
                + path("M-102 5H102L66 53H-66Z",VANILLA)
                + path("M-73 14L0 47L73 14M-79 36L-52 26M79 36L52 26","none",COCOA,5))
    if key == "market_fish":
        return (path("M-53-65Q-36-87 2-59Q38-87 53-65L11-48Q55-29 76 28Q80 66 57 57Q0 43-57 57Q-80 66-76 28Q-55-29-11-48Z",ICE)
                + path("M-53-5Q-23-18 0-4Q23 9 53-5Q79 46 60 49Q0 36-60 49Q-79 46-53-5Z",BLUE,"none")
                + rect(-19,-55,38,11,5,CHERRY,INK,4)
                + path("M11 16Q30-17 50 3L40 15L49 35Q27 44 11 16Z",RED,INK,4)
                + oval(-10,16,32,21,ORANGE,INK,5) + dot(-26,12,5,INK,"none")
                + path("M-6 1Q8 13-4 30","none",MILK,7) + dot(-29,-15,6,MILK,"none"))
    if key == "market_floss":
        return (rect(-9,-2,18,65,8,CRUMB,INK,5)
                + path("M-8 24C-38 41-59 19-53 9C-103 6-99-46-62-42Q-57-75-19-59"
                       "C-3-89 39-76 41-54Q88-64 80-21Q95 18 46 14Q26 44-8 24Z",PINK)
                + path("M-64-17Q-45-36-23-17Q-4-38 20-23Q35-34 52-24","none","#ffddea",11)
                + place(star(GOLD),42,-49,14,.61))
    if key == "market_lantern":
        return (path("M-31-44Q0-95 31-44M0 33V61","none",INK,7)
                + rect(-43,-56,86,101,12,GOLD)
                + oval(0,-6,85,48,RED)
                + oval(0,-6,55,47,"none",CHERRY,5)+oval(0,-6,28,47,"none",CHERRY,5)
                + path("M0-43L36-6L0 31L-36-6Z",GOLD,INK,4)
                + place(heart(CHERRY),0,-4,0,.6)
                + path("M-17 48L-21 59M0 48V61M17 48L21 59","none",RED,8))
    if key == "market_yam":
        piece = (path("M-44-33Q-48 27-26 52Q0 69 27 44Q50 23 44-33Z",GRAPE)
                 + oval(0,-30,44,23,GOLD) + path("M-23-29Q-8-39 18-33","none",CRUMB,7)
                 + path("M-25 9l5 4M18 16l-6 3M-7 32l-6-2","none",LILAC,6))
        return (place(piece,-43,3,-20,.94)+place(piece,45,3,21,.94)
                + path("M-39-50Q-52-62-37-72M0-49Q-13-61 0-73M39-50Q26-62 39-72","none",MILK,7))
    if key == "market_bubbles":
        bubble = (dot(0,0,29,ICE,INK,5) + shine(-12,-11,1.1)
                  + path("M3 19Q19 16 19 3","none",LILAC,6))
        return (rect(-72,-17,70,74,13,BLUE)+rect(-75,-32,76,23,8,MINT)
                + place(star(MILK),-37,20,17,.69)
                + path("M26 49L58-28","none",INK,15) + path("M26 49L58-28","none",GOLD,6)
                + dot(65,-42,28,GOLD)+dot(65,-42,15,ICE,INK,4)
                + place(bubble,3,-44,0,.83) + place(bubble,-49,-58,0,.57) + place(bubble,73,23,0,.54))
    if key == "market_lion":
        eye = (dot(0,0,33,VANILLA) + dot(0,0,21,NAVY,"none")
               + dot(-5,-7,8,MILK,"none") + dot(6,6,4,MILK,"none"))
        return (dot(-72,-40,20,RED)+dot(72,-40,20,RED)
                + rect(-79,-54,158,94,40,CHERRY)
                + path("M-68 21Q-80 63-30 46Q0 76 30 46Q80 63 68 21Z",MILK)
                + oval(0,30,44,20,RED)+path("M-25 31H25","none",GOLD,6)
                + place(eye,-44,-10)+place(eye,44,-10)
                + path("M-78-42Q-52-74-19-38M78-42Q52-74 19-38","none",MILK,11)
                + dot(0,-48,21,GOLD,INK,5)+dot(0,-48,9,RED,"none")
                + oval(0,13,19,12,ORANGE,INK,4))

    if key == "toy_bear":
        return (dot(-43,-46,24,CRUST)+dot(43,-46,24,CRUST)
                +dot(-43,-46,13,PEACH,"none")+dot(43,-46,13,PEACH,"none")
                + oval(0,31,47,31,CRUST)+oval(-46,37,26,20,CRUMB)+oval(46,37,26,20,CRUMB)
                + oval(0,-20,58,47,CRUST)+oval(0,-5,27,19,VANILLA,"none")
                + dot(-24,-25,7,INK,"none")+dot(24,-25,7,INK,"none")
                + oval(0,-11,10,7,INK,"none")+path("M-13 0Q-5 9 0 0Q5 9 13 0","none",INK,4)
                + place(heart(CHERRY),0,34,0,.72))
    if key == "toy_duck":
        return (path("M41 4L60-31","none",INK,8)
                + dot(53,-41,14,MINT) + dot(78,-30,14,MINT)
                + dot(53,-41,5,MILK,"none") + dot(78,-30,5,MILK,"none")
                + path("M-39 4C-98-36-30-101-2-54Q16-28-9-9Q32 4 84-9Q77 65 10 54H-23Q-61 52-39 4Z",GOLD)
                + path("M-61-36Q-118-40-89-16Q-72-10-57-23Z",ORANGE)
                + dot(-37,-40,7,INK,"none") + oval(-28,-23,11,6,PEACH,"none")
                + path("M-2 18Q16 8 53 14Q31 54-2 34Z",CRUMB,TOAST,5)
                + dot(-23,47,15,BLUE)+dot(44,47,15,BLUE))
    if key == "toy_blocks":
        return (rect(-79,8,53,53,6,BLUE)+rect(-26,8,55,53,5,GOLD)+rect(29,8,53,53,6,RED)
                + rect(-57,-31,115,38,5,MINT)
                + path("M-47-32L0-73L47-32Z",RED) + dot(0,-47,8,VANILLA,INK,4)
                + dot(-53,34,12,ICE,"none") + place(star(VANILLA),1,33,0,.52)
                + path("M43 45L55 21L68 45Z",PEACH,"none"))
    if key == "toy_kite":
        return (path("M-2 53C43 65 59-20 94 29","none",NAVY,5)
                + path("M36 9L52 23L67 10L70 31L52 23L41 40Z",PINK,INK,4)
                + place(path("M0-68L63-16L0 60L-63-16Z",GOLD)
                        + path("M0-68V-16H-63ZM0-16H63L0 60Z",RED,INK,5)
                        + path("M-63-16L0 60V-16Z",BLUE,INK,5)
                        + dot(0,-16,10,CRUMB,INK,4),-23,-3,-21))
    if key == "toy_yoyo":
        return (path("M-21-6C-18-64 91-99 96-45Q97-21 73-28C43-48 93-87 100-45","none",INK,5)
                + dot(6,1,57,NAVY) + dot(-15,3,57,BLUE) + dot(-36,4,57,RED)
                + dot(-36,4,40,CHERRY,CRUMB,5)+place(star(GOLD),-36,4,-12,.85)
                + path("M-93-35L-81-50M-65-62L-54-66","none",MILK,7))
    if key == "toy_boat":
        return (path("M-56 15L0-68L57 15Z",MILK)+path("M0-68V10H57Z",ICE,INK,4)
                + path("M-99-15L-53 48H53L99-15L0 10Z",BLUE)
                + path("M-99-15L0 10L53 48H-53Z",ICE,INK,5)
                + path("M-77 56Q-59 70-41 56Q-23 70-5 56Q13 70 31 56Q49 70 67 56","none",BLUE,6)
                + place(heart(RED),-20,25,0,.49))
    if key == "toy_jack":
        return (path("M-2-17L-18-5L22 6L-21 15L11 26","none",INK,9)
                + place(rect(-68,-11,136,22,6,GRAPE),10,2,17)
                + rect(-64,9,128,49,7,LILAC)+rect(-72,4,144,16,6,GOLD)
                + place(star(MILK),0,39,0,.48)
                + place(oval(0,0,11,26,MILK),-26,-50,-23)
                + place(oval(0,0,11,27,MILK),18,-49,13)
                + oval(-2,-27,42,24,MILK)
                + dot(-21,-28,5,INK,"none")+dot(17,-28,5,INK,"none")
                + path("M-7-22L-2-18L3-22","none",PINK,5))
    if key == "toy_puzzle":
        return (place(path("M-34-35H-13C-36-68 36-68 13-35H34V-11C1-34 1 34 34 11V35"
                           "H11C33 1-33 1-11 35H-34V11C-68 34-68-34-34-11Z",MINT),
                      -41,-2,-12)
                + place(path("M-34-35H-11C-35-1 35-1 11-35H34V-11C68-34 68 34 34 11V35"
                             "H11C35 68-35 68-11 35H-34V11C-68 34-68-34-34-11Z",GOLD),
                        46,-9,16,.95))
    if key == "toy_robot":
        return (path("M0-33V-66","none",INK,7)+dot(0,-64,12,CHERRY)
                + rect(-93,-22,186,46,12,ORANGE) + rect(-74,-41,148,96,20,BLUE)
                + rect(-56,-26,112,43,13,NAVY)
                + dot(-26,-4,10,ICE,"none")+dot(26,-4,10,ICE,"none")
                + rect(-35,27,70,17,6,MILK,INK,4)
                + path("M-16 28V42M0 28V42M16 28V42","none",INK,4))
    if key == "toy_carousel":
        return (path("M0-36V56M-62-15V56M62-15V56","none",INK,10)
                + path("M0-36V56M-62-15V56M62-15V56","none",GOLD,4)
                + path("M-91-21Q-42-35 0-69Q52-32 91-21Q72 11 45-12Q22 9 0-12Q-22 9-45-12Q-75 11-91-21Z",PINK)
                + path("M-66-18L-27-38L-38-18ZM-13-20L0-50L13-20ZM66-18L27-38L38-18Z",MILK,"none")
                + place(star(GOLD),0,-56,0,.64)
                + path("M-47 3L-24-15L-21-4L-8 12H21Q48-2 45 18Q38 9 32 24L41 45H27L17 31"
                       "H-9L-15 45H-28L-22 18L-30 7Q-48 17-47 3Z",MILK,INK,4)
                + dot(-31,1,3.5,INK,"none")+path("M-5 14Q5 37 15 14Z",CHERRY,INK,4)
                + rect(-82,46,164,17,7,GRAPE,INK,5))
    raise KeyError(key)
