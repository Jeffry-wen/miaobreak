"""Publisher-side art for 星夜好眠. Only the finished PNGs reach the clients."""
from costumes import (BLUE, GOLD, INK, LEAF, LILAC, MILK, MINT, NAVY, ORANGE, PINK,
                      RED, dot, flower, heart, illustration, oval, path, place, rect, star)

outfits = {
    "night_pillow": (5, "knit", LILAC, PINK, 0),
    "night_lamp": (1, "brim", NAVY, MINT, 1),
    "night_book": (0, "beret", LEAF, GOLD, 2),
    "night_whale": (4, "cap", BLUE, LILAC, 0),
    "night_tea": (6, "bloom", MINT, MILK, 2),
    "night_clock": (3, "bow", BLUE, GOLD, 1),
    "night_cloud": (1, "knit", PINK, MILK, 0),
    "night_planet": (5, "pilot", NAVY, GOLD, 1),
    "night_note": (2, "phones", LILAC, MINT, 2),
    "night_moon": (4, "crown", NAVY, LILAC, 0),
}


def portrait(key):
    props = {
        "night_pillow": (path("M-90-45Q-110-90-58-59Q0-74 58-59Q110-90 90-45"
                              "Q78 0 90 45Q110 90 58 59Q0 74-58 59Q-110 90-90 45Q-78 0-90-45Z", "#b0dafa")
                         + place(star(MILK), -28, -4, -14, 1.1) + place(star(GOLD), 38, 15, 12, .65)),
        "night_lamp": (oval(0,-47,31,39,MINT)+rect(-54,-52,108,109,30,"#ffe79e")
                       + place(star(ORANGE),0,3)+rect(-54,-62,108,21,10,NAVY)+rect(-59,45,118,23,11,MINT)),
        "night_book": (rect(-92,-58,184,120,15,LEAF)
                       + path("M0-37Q-42-64-78-49V40Q-35 29 0 53Q35 29 78 40V-49Q42-64 0-37V53",MILK)
                       + place(heart(PINK),-38,-9,6,.61)+path("M22-20L60-27M22 0L60-6M22 20L45 16", "none", NAVY,4)),
        "night_whale": (path("M-80 10Q-88-68-18-52Q25-43 39 17Q52-37 97-20Q98 45 25 51Q-65 71-80 10Z",BLUE)
                        + path("M-72 29Q5 42 41 24Q26 66-37 52Z", MILK)
                        +dot(-49,-7,7,INK)+path("M-19-64Q-16-90-43-88M-11-64Q4-88 16-80","none",BLUE,9)),
        "night_tea": (oval(53,5,42,32,MILK)+rect(-70,-37,132,101,33,MILK)
                      +oval(-4,-36,65,19,LEAF)+place(flower(PINK),-4,16,0,.67)
                      +path("M-20-62Q-41-72-20-90M18-62Q-3-72 18-90","none",MILK,9)),
        "night_clock": (oval(-47,-51,35,24,RED)+oval(47,-51,35,24,RED)+dot(0,3,67,ORANGE)
                        +dot(0,3,53,MILK)+path("M-27-15L0 3V-33","none",NAVY,9)+dot(0,3,7,RED)),
        "night_cloud": (path("M-66 45C-119 42-107-35-59-27C-51-93 26-91 44-39C105-52 118 46 67 45Z",MILK)
                        +path("M-45-3Q-35 10-25-3M22-3Q32 10 42-3")+oval(-42,15,13,7,PINK,"none")
                        +oval(39,15,13,7,PINK,"none")+place(star(GOLD),55,-50,12,.65)),
        "night_planet": (dot(0,0,64,LILAC)+dot(12,-34,12,"#e9d6ff","none")
                         +path("M-64-9C-199 123 175-19 60-36Q131-44 92 0Q0 69-89 59Q-125 50-64-9Z",GOLD)
                         +place(star(MILK),-66,-51,0,.62)),
        "night_note": (path("M-38 32V-42L52-65V11H35V-29L-21-14V32Z",MINT)
                       +oval(-50,31,29,23,MINT)+oval(23,16,29,23,MINT)+place(heart(PINK),-78,-43,-13,.58)),
        "night_moon": (path("M28-76C-118-78-101 104 43 57Q87 39 86-5C33 48-40-19 28-76Z", GOLD)
                       +place(star(MILK),48,-49,4,1.04)+dot(-48,-7,8,ORANGE,"none")
                       +dot(-21,32,6,ORANGE,"none")),
    }
    return illustration(outfits[key], props[key])
