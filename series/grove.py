# MiaoBreak · Jeffry＆Lumos
"""Publisher artwork for 蘑菇森林, 海底邻居, 云朵气象站 and 花园来信."""
from costumes import (BLUE, COCOA, GOLD, INK, LEAF, LILAC, MILK, MINT, NAVY, ORANGE,
                      PINK, RED, dot, flower, heart, leaf, oval, path, place, rect, star)

MOSS, LIME, HONEY = "#42875b", "#cce578", "#ffdd91"
FOAM, SEA, CORAL = "#cafff9", "#347dac", "#ff725d"
ROSE, PLUM, BLUSH = "#d9456d", "#7954af", "#ffc6ce"

outfits = {
    "grove_spots": (4, "beret", RED, MILK, 1),
    "grove_snail": (0, "sprout", LEAF, HONEY, 0),
    "grove_acorn": (2, "knit", COCOA, HONEY, 2),
    "grove_hedgehog": (3, "brim", MOSS, ORANGE, 0),
    "grove_berries": (6, "straw", HONEY, ROSE, 1),
    "grove_beetle": (1, "band", LIME, MOSS, 2),
    "grove_nest": (5, "bloom", LIME, MILK, 0),
    "grove_stump": (2, "cap", MOSS, COCOA, 1),
    "grove_firefly": (1, "moon", PLUM, GOLD, 0),
    "grove_lodge": (0, "witch", MOSS, HONEY, 0),

    "tide_turtle": (6, "cap", MINT, SEA, 1),
    "tide_crab": (2, "band", CORAL, GOLD, 0),
    "tide_octopus": (1, "chef", ROSE, MINT, 2),
    "tide_jelly": (5, "bow", FOAM, LILAC, 1),
    "tide_puffer": (0, "mask", SEA, FOAM, 0),
    "tide_seahorse": (3, "bloom", BLUE, GOLD, 2),
    "tide_starfish": (4, "straw", GOLD, CORAL, 0),
    "tide_ray": (1, "pilot", BLUE, MINT, 1),
    "tide_shrimp": (2, "rail", CORAL, FOAM, 2),
    "tide_pearl": (5, "crown", SEA, BLUSH, 0),

    "sky_sun": (1, "brim", ORANGE, LIME, 0),
    "sky_rainbow": (4, "bow", MINT, GOLD, 2),
    "sky_umbrella": (6, "cap", PINK, SEA, 1),
    "sky_windsock": (3, "pilot", CORAL, FOAM, 2),
    "sky_flash": (5, "phones", GOLD, NAVY, 0),
    "sky_flake": (2, "knit", BLUE, FOAM, 1),
    "sky_balloon": (0, "mask", RED, GOLD, 2),
    "sky_cups": (4, "rail", NAVY, PINK, 0),
    "sky_twister": (6, "band", LILAC, SEA, 1),
    "sky_dew": (3, "moon", SEA, FOAM, 0),

    "bloom_letter": (0, "rail", MOSS, MILK, 0),
    "bloom_tulip": (2, "bow", ROSE, BLUSH, 2),
    "bloom_bee": (1, "phones", HONEY, COCOA, 1),
    "bloom_can": (3, "straw", HONEY, MINT, 0),
    "bloom_dove": (4, "pilot", LILAC, ROSE, 1),
    "bloom_card": (6, "beret", SEA, CORAL, 2),
    "bloom_stamp": (5, "brim", LILAC, MINT, 0),
    "bloom_box": (0, "cap", RED, GOLD, 1),
    "bloom_clover": (1, "sprout", LIME, GOLD, 2),
    "bloom_rose": (4, "bloom", ROSE, BLUSH, 0),
}


def _pair(shape):
    return shape + '<g transform="scale(-1 1)">' + shape + '</g>'


def _smile(x=0, y=0, scale=1):
    eyes = _pair(oval(22, 0, 5, 7, INK, "none") + oval(30, 11, 8, 4, PINK, "none"))
    return place(eyes + path("M-7 6Q0 16 7 6", "none", INK, 4), x, y, 0, scale)


def _bubble(x, y, radius=12):
    return dot(x, y, radius, FOAM, SEA, 4) + dot(x-3, y-3, radius*.35, "white", "none")


def _cap(color):
    return (path("M-78-8C-54-86 49-88 78-8Q89 22 0 15Q-91 22-78-8Z", color)
            + ''.join(oval(x,y,r,r*.8,MILK,"none") for x,y,r in
                      ((-45,-16,12),(4,-39,16),(43,-14,11),(-8,-3,7))))


def prop(key):
    # 蘑菇森林
    if key == "grove_spots":
        return (place(leaf(),-21,54,0,.85) + place(leaf(),22,56,103,.78)
                + path("M-32-9L-42 35C-47 70 47 70 42 35L32-9Z",MILK)
                + place(_cap(RED),0,-9) + _smile(0,25,.91))
    if key == "grove_snail":
        return (path("M27-12L13-51M63-12L75-55") + dot(12,-52,8,MINT)+dot(75,-56,8,MINT)
                + path("M-94 37Q-69 68 51 54C117 40 84-36 44-25Q13-26 8 22Z",LIME)
                + dot(-30,-6,53,ORANGE)
                + path("M-73-17C-60-65 23-33 0 10C-15 39-65 16-45-9Q-31-24-23-7","none",HONEY,10)
                + _smile(52,1,.74))
    if key == "grove_acorn":
        return (place(leaf(),-9,-44,-28,.9) + path("M4-47L20-73","none",INK,12)
                + path("M-58-13Q-62 44-18 53L0 64L17 53Q62 44 58-13Z",ORANGE)
                + path("M-70-6C-98-76 98-76 70-6Q0-21-70-6Z",COCOA)
                + path("M-47-28L-32-41L-16-28L0-41L16-28L32-41L47-28","none",HONEY,5)
                + _smile(0,12))
    if key == "grove_hedgehog":
        return (path("M-70 30L-95 11L-75-4L-90-31L-58-29L-54-59L-27-47L-12-72"
                     "L10-53L31-66L38-45L66-51L67-26L89-17L74 2L84 24L50 48H-52Z",COCOA)
                + dot(-40,-19,18,HONEY) + dot(29,-26,17,HONEY)
                + path("M-65 19Q-83-31-21-16Q14-45 52-13L90 17Q83 60-9 54Q-50 55-65 19Z",HONEY)
                + oval(86,13,13,10,INK) + _smile(13,7,1.1)
                + oval(-41,48,15,10,MILK) + oval(36,48,15,10,MILK))
    if key == "grove_berries":
        berries = ''.join(dot(x,y,21,c,INK,4)+dot(x-6,y-6,5,MILK,"none")
                          for x,y,c in ((-37,-29,PLUM),(0,-36,RED),(38,-26,PLUM),
                                        (-53,-6,ROSE),(-16,-11,RED),(18,-7,PLUM),(51,-4,ROSE)))
        handle = "M-69 3C-69-95 69-95 69 3"
        return (path(handle,"none",INK,15) + path(handle,"none",HONEY,6)
                + place(leaf(),0,-26,-19) + place(leaf(),18,-18,102,.77) + berries
                + path("M-78 5L-55 57H55L78 5Z",ORANGE)
                + path("M-36 16L-27 51M0 16V51M36 16L27 51M-59 34H59","none",HONEY,8)
                + rect(-89,-1,178,19,9,HONEY))
    if key == "grove_beetle":
        return (_pair(path("M-27 1L-67-20L-74-39M-32 18H-78L-88 28M-28 37L-59 50V59"))
                + path("M-19-28L-8-52L-20-71L0-61L21-72L9-51L18-27Z",NAVY)
                + oval(0,-17,42,31,NAVY) + _pair(dot(19,-22,6,MILK,"none"))
                + oval(0,26,54,35,MINT)+path("M0-7V59")
                + _pair(path("M-37 23Q-32 12-24 11","none",FOAM,7)))
    if key == "grove_nest":
        def chick(color):
            return (dot(0,0,31,color)+_pair(dot(13,-6,4,INK,"none"))
                    + path("M-8 5L0 1L8 5L0 12Z",ORANGE,INK,3))
        return (place(chick(HONEY),1,-35) + place(chick(LILAC),-50,-13,-13)
                + place(chick(BLUE),49,-14,10)
                + path("M-90 3Q0 23 90 3Q73 65 0 59Q-73 65-90 3Z",COCOA)
                + path("M-65 20L23 42M-21 46L65 21M-44 39L10 22","none",HONEY,7)
                + place(leaf(),-54,19,-18,.84))
    if key == "grove_stump":
        return (place(leaf(),28,-34,-22,.94)+place(leaf(),33,-29,118)
                + path("M-72-31Q-60-3-91 42L-45 36L-30 55H33L45 39L85 47Q58 13 72-31Z",COCOA)
                + oval(0,-30,73,32,HONEY) + oval(0,-29,48,20,"none",COCOA,4)
                + oval(0,-27,19,9,"none",COCOA,4)
                + path("M-50 3L-52 19M-19 23V40M49 6L47 27","none",ORANGE,6)
                + place(_cap(RED),-69,-27,-20,.43))
    if key == "grove_firefly":
        return (rect(-64,-44,128,105,24,NAVY) + rect(-54,-66,108,22,8,COCOA)
                + path("M-48-44H48M-42-27V-5","none",FOAM,6)
                + oval(-12,-1,18,12,MINT) + oval(23,-5,17,13,MINT)
                + dot(4,19,24,GOLD) + dot(4,19,11,MILK,"none")
                + place(star(GOLD),-77,-33,10,.54)+place(star(GOLD),77,-30,-8,.39))
    if key == "grove_lodge":
        return (rect(-59,-25,118,79,18,MILK) + rect(31,-65,22,47,4,HONEY)
                + place(_cap(ROSE),0,-11,0,1.08)
                + path("M-38 55V26C-38 4-4 4-4 26V55Z",MINT) + dot(-14,33,4,INK,"none")
                + dot(27,28,16,GOLD) + path("M11 28H43M27 12V44","none",INK,4)
                + _pair(place(leaf(),56,53,106,.75)) + place(star(GOLD),-72,-50,-12,.65))

    # 海底邻居
    if key == "tide_turtle":
        return (path("M-62 1L-94-8L-66 21Z",LIME)
                + place(oval(0,0,26,11,LIME),-48,42,-25)
                + place(oval(0,0,26,11,LIME),18,42,25)
                + oval(61,-15,32,29,LIME) + dot(71,-24,6,INK,"none")
                + path("M73-7Q81-1 90-8","none",INK,4)
                + path("M-76 20C-77-78 36-83 38 20Z",MINT)
                + path("M-53-8L-35-34H-5L12-8L-4 16H-36ZM-70-12L-53-8M12-8L32-16",MOSS,INK,4)
                + rect(-82,15,128,22,11,LIME) + _bubble(85,-61,8))
    if key == "tide_crab":
        return (_pair(path("M-42 24L-79 44M-31 34L-50 58M-47 5L-90 18M-40 10L-74-20","none",INK,9)
                      + path("M-81-9Q-116-30-89-62L-70-34L-54-61Q-29-21-65-9Z",CORAL)
                      + dot(-21,-14,14,MILK)+dot(-21,-16,6,INK,"none"))
                + oval(0,20,57,33,CORAL)+path("M-11 12Q0 28 11 12")
                + _pair(oval(-29,16,8,5,BLUSH,"none")))
    if key == "tide_octopus":
        return (path("M-45-3C-51-89 54-88 46-3Q89 44 87 1C117 2 90 75 46 35"
                     "Q20 82 0 41Q-27 87-48 36Q-94 70-95 9Q-67 36-45-3Z",PINK)
                + _pair(dot(21,-18,6,INK,"none")+dot(66,35,6,BLUSH,"none"))
                + oval(0,0,13,10,BLUSH)+dot(0,0,4,INK,"none")
                + path("M-30-36L-20-45","none",MILK,8)+_bubble(78,-44))
    if key == "tide_jelly":
        return (''.join(place(path("M0 0Q-20 21 0 36Q17 51-4 66","none",c,w),x,-12)
                        for c,w in ((INK,15),(LILAC,7)) for x in (-40,-11,19,48))
                + path("M-73 4C-73-94 73-94 73 4Q59 31 38 8Q18 30 0 8Q-21 32-38 8Q-55 33-73 4Z",FOAM)
                + path("M-46-27L-31-42","none",BLUE,9)+_smile(0,-17)+_bubble(-79,-53,9))
    if key == "tide_puffer":
        return (path("M41 5Q73-31 94-23Q82 4 94 30Q68 33 41 5Z",ORANGE)
                + path("M-72-6L-85-22L-60-26L-59-52L-31-44L-15-68L1-46L31-56L32-30L63-25"
                       "L47-3L65 22L38 25L34 54L8 43L-15 63L-32 44L-60 50L-60 27L-84 21Z",GOLD)
                + oval(-14,11,49,32,MILK,"none") + place(_pair(dot(20,-9,6,INK,"none")),-14)
                + dot(-14,11,9,CORAL,INK,4)+_bubble(75,-48,10))
    if key == "tide_seahorse":
        return (path("M13-31Q75-52 53-12Q97 6 51 19Q61 49 21 33Z",CORAL)
                + path("M-45-30Q-47-72 6-54L24-70L20-50L45-47L31-28Q10-8 27 11"
                       "C63 58-38 84-39 36Q-33 14-19 31Q-14 46-5 37Q-45 5-32-12"
                       "L-74-6L-77-27Z",ORANGE)
                + dot(-18,-33,7,INK,"none") + path("M-20 0L-5-4M-18 12L-3 8","none",HONEY,6)
                + _bubble(-68,-55,10)+_bubble(72,41,8))
    if key == "tide_starfish":
        return (path("M-24-24Q0-110 24-24Q145-29 41 13Q88 105 0 39Q-88 105-41 13Q-145-29-24-24Z",ORANGE)
                + _smile(0,0,.87)
                + _pair(dot(55,-11,6,HONEY,"none")+dot(39,37,6,HONEY,"none"))
                + dot(0,-40,7,HONEY,"none"))
    if key == "tide_ray":
        return (path("M16 19Q43 79 91 43","none",INK,10)
                + path("M-103-48Q-31-26 0-38Q35-26 103-48Q58 59 0 46Q-61 62-103-48Z",SEA)
                + path("M-61 3Q0-36 61 3Q0 83-61 3Z",FOAM)
                + _pair(dot(53,-19,7,BLUE,"none")) + _smile(0,6,.84) + _bubble(24,-57,9))
    if key == "tide_shrimp":
        return (path("M-49-29Q-95-51-54-69M-47-35Q-43-77-6-67","none",INK,5)
                + path("M-39 25C-124 28-81-58-5-46C77-42 85 16 56 33L10 36Q53-7-17 7Z",CORAL)
                + path("M34 24Q80-7 97 35L67 40L82 62Q40 67 34 24Z",ORANGE)
                + path("M2-38L-9-1M31-27L14 0M54-6L32 9","none",BLUSH,8)
                + dot(-45,-11,7,INK,"none") + path("M-33 13L-51 42M-12 5L-26 43M7 5L-2 38"))
    if key == "tide_pearl":
        return (path("M-75 21C-132-47-61-56-55-43Q-34-79-12-60Q23-83 41-53Q94-66 82-28Q114-12 74 21Z",BLUSH)
                + path("M-36 12L-55-41M-8 9L-12-57M20 9L40-49M43 15L78-26","none",PINK,7)
                + oval(0,24,85,27,PLUM)+dot(0,3,39,FOAM)+dot(-13,-10,13,"white","none")
                + path("M-87 19Q0 63 87 19Q48 91 0 55Q-57 88-87 19Z",LILAC)
                + place(star(GOLD),54,-39,16,.72) + _bubble(-83,-55,9))

    # 云朵气象站
    if key == "sky_sun":
        return (place(''.join(place(path("M0-38V-53","none",ORANGE,9),angle=i*45)
                              for i in range(8))+dot(0,0,33,GOLD),-33,-19)
                + path("M-38 54C-89 51-82-1-45 2Q-27-44 4-19Q54-44 60 2C107 7 95 56 63 54Z",MILK)
                + _smile(9,15))
    if key == "sky_rainbow":
        return (''.join(path(f"M-{r} 29A{r} {r} 0 0 1 {r} 29","none",c,w)
                        for r,c,w in ((66,INK,57),(81,CORAL,16),(66,GOLD,16),(51,MINT,16)))
                + _pair(path("M44 48Q15 27 39 20Q47-1 68 12Q94 4 93 26Q111 39 87 48Z",MILK)))
    if key == "sky_umbrella":
        return (path("M0-72V34Q-17 77-43 38","none",INK,11)
                + path("M-91 1C-69-83 69-83 91 1Q60-21 34 3Q0-19-34 3Q-61-21-91 1Z",PINK)
                + path("M-34 3Q-28-50 0-62Q25-54 34 3Q0-19-34 3Z",GOLD)
                + path("M-76 19L-85 39M55 30L43 50M79 14L71 30","none",BLUE,8))
    if key == "sky_windsock":
        return (path("M-71-53V55","none",INK,10)+dot(-71,-59,10,GOLD)
                + path("M-67-45L-34-18L-68 15") + path("M-33-50L88-23V22L-33 17Z",RED)
                + path("M-5-43V18H21V-38ZM47-32V20H69V-28Z",MILK,"none")
                + oval(-34,-16,13,34,BLUSH)+path("M-8 35H64M42 50H89","none",SEA,7))
    if key == "sky_flash":
        return (path("M-71 5Q-109-35-61-43Q-40-90 6-55Q43-75 53-42Q96-29 68 5Z",NAVY)
                + path("M-6-27L-45 23H-9L-26 65L48-1H12L32-27Z",GOLD)
                + _pair(path("M68 19L59 39M89 16L82 32","none",BLUE,8)))
    if key == "sky_flake":
        return (''.join(place(path("M0 0V-63M-19-48L0-32L19-48","none",c,w),angle=60*i+30)
                        for c,w in ((SEA,17),(FOAM,8)) for i in range(6))
                + dot(0,0,24,MILK,SEA,5) + _smile(0,-3,.52)
                + _pair(place(star(GOLD),81,-30,10,.42)))
    if key == "sky_balloon":
        return (path("M-57-22L-25 40H25L57-22",FOAM)
                + oval(0,-23,63,45,RED) + oval(0,-23,30,45,HONEY)
                + rect(-31,25,62,35,9,COCOA)+rect(-35,20,70,14,5,ORANGE)
                + _pair(path("M67-47H93M79-31H100","none",SEA,6)))
    if key == "sky_cups":
        rotor = (path("M0 0H53","none",INK,8) + path("M46-18V18Q104 18 85-18Z",GOLD))
        return (rect(-43,42,86,17,8,SEA) + rect(-7,-20,14,65,5,MILK)
                + ''.join(place(rotor,0,-12,i*120,.8) for i in range(3))
                + dot(0,-12,20,CORAL)+dot(-5,-17,6,MILK,"none")
                + path("M-87-23H-71M-96-4H-63M40 33H65","none",MINT,8))
    if key == "sky_twister":
        return (path("M-58-30L56-43L-18 54Q0 10-58-30Z",LILAC)
                + ''.join(place(rect(-r,-11,2*r,23,12,c),x,y,-9) for x,y,r,c in (
                    (0,-42,86,LILAC),(5,-16,69,FOAM),(9,10,52,BLUE),(-2,34,34,FOAM),(-17,54,16,LILAC)))
                + place(leaf(),78,20,72,.63)+place(star(GOLD),-77,3,9,.44))
    if key == "sky_dew":
        return (path("M0-72C-12-45-65-15-54 25C-43 77 42 77 54 25C65-15 12-45 0-72Z",SEA)
                + path("M-45 15Q-4 38 46 11Q41 55 0 53Q-41 54-45 15Z",MINT,"none")
                + path("M-36 2Q-35-6-18-24","none",MILK,9)
                + place(star(GOLD),7,7,12,.83) + _pair(place(star(FOAM),73,-26,0,.47)))

    # 花园来信
    if key == "bloom_letter":
        return (rect(-90,-52,180,108,13,BLUSH)+path("M-83 49L0-11L83 49",MILK)
                + path("M-85-43L0 19L85-43",MILK)+place(heart(ROSE),0,7,0,.83)
                + place(flower(RED),-70,-38,4,.61))
    if key == "bloom_tulip":
        def tulip(color):
            return (path("M0 0V84","none",MOSS,7)
                    + path("M-26-27L-12-14L0-30L12-14L26-27C37 48-37 48-26-27Z",color))
        return (place(tulip(PINK),-50,-13,-32)+place(tulip(GOLD),48,-14,31)
                + place(tulip(RED),0,-38)+_pair(place(leaf(),7,50,91,.91))
                + place(heart(BLUSH),0,39,0,.6))
    if key == "bloom_bee":
        return (oval(-33,-32,28,34,FOAM)+oval(7,-32,23,33,FOAM)
                + path("M-59-1L-94 14L-53 27Z",INK)+oval(-1,11,70,43,GOLD)
                + path("M-37-20V42M-10-24V46","none",INK,12)
                + _smile(36,4,.7)+path("M38-30L42-48M53-22L67-41")
                +dot(42,-48,6,INK)+dot(67,-41,6,INK))
    if key == "bloom_can":
        return (oval(52,7,43,36,"none",INK,19)+oval(52,7,43,36,"none",MINT,8)
                + path("M-30 23L-91-34L-71-43L-16-7Z",MINT)
                + place(rect(-19,-10,38,20,9,BLUE),-82,-37,-44)
                + rect(-48,-28,104,85,17,MINT)+rect(-55,-40,118,17,8,FOAM)
                + place(flower(MILK),4,15,12,.73))
    if key == "bloom_dove":
        return (path("M-60-23L-93-7L-62 2Z",GOLD)
                + path("M-69-5Q-53-60-14-24L41 0L88-18L75 5L93 24L40 23Q-48 99-69-5Z",MILK)
                + path("M-21 13Q-20-54 58-64L39-43L61-45L42-23L64-23Q30 18-21 13Z",FOAM)
                + dot(-43,-13,6,INK,"none")+place(leaf(),-80,-8,-66,.59))
    if key == "bloom_card":
        return (rect(-90,-54,180,113,9,MILK)+rect(-78,-41,97,84,6,BLUSH,INK,4)
                + dot(-35,-14,18,RED,"none")
                + path("M-76 22L-56 7L-38 19L-12-11L17 17V41H-76Z",PLUM,"none")
                + rect(44,-42,31,34,1,BLUE,INK,3)+place(star(MILK),60,-26,0,.31)
                + path("M34 10H74M34 23H74M34 36H59","none",INK,4))
    if key == "bloom_stamp":
        return (rect(-67,-57,134,114,11,MILK)
                + ''.join(dot(x,y,8,MILK,INK,3) for x in (-66,66) for y in range(-37,44,26))
                + rect(-51,-43,102,86,5,LILAC,INK,4)+place(flower(MILK),0,-4,4,.94)
                + path("M20 21Q39 7 60 19T98 15M20 39Q39 25 60 37T98 33","none",PLUM,5))
    if key == "bloom_box":
        return (rect(-58,-52,116,107,16,RED)
                + path("M-70-29Q-70-68 0-68Q70-68 70-29Z",CORAL)
                + rect(-40,-16,80,16,6,INK)+rect(-29,10,58,31,3,MILK,INK,4)
                + path("M-28 12L0 31L28 12","none",INK,4)
                + rect(-65,47,130,14,6,COCOA)+place(flower(GOLD),53,-33,0,.51))
    if key == "bloom_clover":
        return (path("M-5 4Q25 32 71 54","none",MOSS,9)
                + ''.join(place(heart(color),x,y,angle,1.05) for color,x,y,angle in (
                    (LEAF,-31,-30,-45),(MINT,23,-30,45),(MOSS,23,24,135),(LIME,-31,24,225)))
                + dot(-4,-3,10,GOLD)+place(star(GOLD),79,-28,4,.57))
    if key == "bloom_rose":
        return (path("M-63 46V-5C-63-94 63-94 63-5V46Z",FOAM)
                + path("M-2-11Q-13 9 4 42","none",MOSS,6)
                + place(leaf(),1,37,-19,.85)+place(leaf(),8,30,98,.68)
                + path("M-34-26C-39-50-3-61 7-40Q42-46 33-9Q6 25-20 1Q-48-8-34-26Z",ROSE)
                + path("M-34-26Q3 5 26-32M-16-40L9-24","none",BLUSH,5)
                + rect(-78,38,156,23,9,GOLD)+_pair(place(star(GOLD),76,-28,19,.55)))
    raise KeyError(key)
