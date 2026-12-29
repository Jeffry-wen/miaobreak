# MiaoBreak · Jeffry＆Lumos
"""Tiny cargo from the solar system and a journey through Chinese folklore."""
from costumes import (BLUE, COCOA, GOLD, INK, LILAC, MILK, MINT, NAVY, ORANGE, PINK, RED,
                      dot, flower, heart, leaf, oval, path, place, rect, star)

JADE = "#269689"
INDIGO = "#43457b"
BLUSH = "#ffb994"
ICE = "#daf6ff"
PLUM = "#943857"

outfits = {
    "cosmo_rocket": (3, "pilot", RED, GOLD, 1),
    "cosmo_probe": (2, "phones", NAVY, MINT, 0),
    "cosmo_rover": (0, "cap", ORANGE, INDIGO, 2),
    "cosmo_saucer": (6, "sprout", JADE, LILAC, 0),
    "cosmo_scope": (1, "brim", INDIGO, GOLD, 1),
    "cosmo_comet": (5, "band", BLUE, PINK, 2),
    "cosmo_earth": (4, "bloom", MINT, BLUE, 0),
    "cosmo_suit": (0, "mask", MILK, NAVY, 2),
    "cosmo_dipper": (3, "knit", NAVY, BLUE, 0),
    "cosmo_eclipse": (1, "moon", PLUM, GOLD, 0),
    "myth_koi": (1, "band", RED, MILK, 1),
    "myth_fan": (3, "bow", JADE, GOLD, 0),
    "myth_gourd": (6, "straw", GOLD, JADE, 2),
    "myth_crane": (5, "bloom", MILK, RED, 0),
    "myth_jade": (0, "moon", MINT, PLUM, 1),
    "myth_peak": (2, "brim", JADE, MINT, 0),
    "myth_boat": (4, "dragon", RED, MINT, 2),
    "myth_knot": (1, "bow", PLUM, GOLD, 1),
    "myth_fox": (3, "witch", RED, GOLD, 0),
    "myth_dragon": (4, "dragon", JADE, GOLD, 0),
}


def prop(key):
    if key == "cosmo_rocket":
        return place(path("M-23 30Q-33 56 0 85Q33 56 23 30Z", ORANGE)
                     + path("M-12 30L0 64L12 30Z", GOLD, "none")
                     + path("M-24-5Q-62-4-61 55L-21 30H21L61 55Q62-4 24-5Z", RED)
                     + path("M-30 33Q-55-37 0-89Q55-37 30 33Z", MILK)
                     + path("M-26-54Q-15-76 0-89L26-54Z", RED)
                     + dot(0,-11,22,NAVY)+dot(-6,-17,8,ICE,"none")
                     + rect(-29,24,58,14,6,BLUE), 0,-6,38,.97)
    if key == "cosmo_probe":
        panel = (rect(-32,-25,64,50,5,INDIGO) + path("M-11-22V22M11-22V22M-29 0H29","none",BLUE,3))
        return (path("M-58 3H58","none",INK,14)+place(panel,-72,3)+place(panel,72,3)
                +rect(-30,-32,60,72,12,GOLD)+rect(-17,-20,34,24,6,MILK)
                +place(path("M-44-11Q0 59 44-11Z",ICE)+path("M0-9V-30")+dot(0,-30,7,RED),0,-38,21)
                +path("M-13 41V56H13V41",MINT))
    if key == "cosmo_rover":
        return (path("M-29-3V-52H-52M26-1L44-37L73-20","none",INK,10)
                +rect(-65,-72,61,33,10,MILK)+dot(-49,-55,8,NAVY)+dot(-22,-55,8,NAVY)
                +place(rect(-21,-12,42,24,6,GOLD),63,-21,18)
                +rect(-84,-9,166,49,14,ORANGE)+rect(-62,2,62,16,5,MILK)
                +dot(52,11,8,MINT)+''.join(dot(x,41,24,NAVY)+dot(x,41,9,ICE,INK,4) for x in (-57,0,57)))
    if key == "cosmo_saucer":
        return (oval(0,-9,61,61,ICE)+oval(0,-21,38,31,MINT)
                +dot(-13,-23,6,INK)+dot(13,-23,6,INK)
                +path("M-7-12Q0-4 7-12","none",INK,3)
                +oval(0,25,72,34,INDIGO)+oval(0,13,103,28,LILAC)
                +''.join(dot(x,y,9,c,INK,4) for x,y,c in ((-64,11,GOLD),(-23,19,ICE),(23,19,GOLD),(64,11,ICE))))
    if key == "cosmo_scope":
        return (path("M-2-8L-41 57M-2-8L36 57M-2-8V43","none",INK,10)
                +place(rect(-107,-8,42,16,4,NAVY)+rect(-78,-18,82,36,6,BLUE)
                       +rect(-24,-26,96,52,8,INDIGO)+rect(54,-32,19,64,5,GOLD)
                       +place(star(GOLD),12,0,0,.42),3,-20,-24)
                +dot(0,0,11,ORANGE)+place(star(GOLD),-65,-54,8,.55))
    if key == "cosmo_comet":
        return (path("M-88 1Q-55-47 97-71L51-31L101-32Q34 52-49 50Z",ORANGE)
                +path("M-46-4L47-40L19-9L67-16L-11 31Z",GOLD,"none")
                +dot(-46,11,51,BLUE)+dot(-61,-5,15,ICE,"none")+dot(-28,29,8,MINT,"none")
                +place(star(MILK),-38,7,6,.61)+place(star(GOLD),62,32,16,.53))
    if key == "cosmo_earth":
        return (dot(0,-6,68,BLUE)
                +path("M-54-45Q-32-74-4-67L-8-48L11-31L-9-14L-23-13L-20 1L-45-10Z",MINT,INK,4)
                +path("M-20 1L16 5L-3 34L-7 52L-26 25Z",MINT,INK,4)
                +path("M49-45Q78-3 48 34L29 17L40-4L19-28Z",MINT,INK,4)
                +path("M-79-15H-42M-65-23H-51M11 18H65","none",MILK,7)
                +place(heart(PINK),66,-50,-8,.56))
    if key == "cosmo_suit":
        return (rect(-59,-27,118,79,23,MILK)+path("M-46 19H46","none",BLUE,9)
                +rect(-34,8,68,41,9,ICE)+dot(-16,30,7,RED)+dot(11,30,7,MINT)
                +rect(-75,-44,150,39,11,RED)+rect(-62,-76,124,83,35,MILK)
                +rect(-47,-61,94,52,24,NAVY)+path("M-29-38Q-24-47-10-47","none",ICE,8)
                +place(star(GOLD),22,-28,14,.34)
                +oval(-67,34,20,23,MILK)+oval(67,34,20,23,MILK))
    if key == "cosmo_dipper":
        chain = "M-96-21L-66-44L-34-41L-6-14L12 29L62 40L90-4L-6-14"
        return (path(chain,"none",INDIGO,13)+path(chain,"none",MILK,5)
                +''.join(place(star(c),x,y,a,s) for x,y,a,s,c in
                         ((-96,-21,-10,.45,GOLD),(-66,-44,-3,.44,MILK),(-34,-41,12,.41,GOLD),
                          (-6,-14,4,.54,MILK),(12,29,0,.55,GOLD),(62,40,17,.52,MILK),(90,-4,23,.65,GOLD))))
    if key == "cosmo_eclipse":
        return (''.join(place(path("M-10-46L0-81L10-46Z",GOLD,INK,4),0,-6,i*30) for i in range(12))
                +dot(0,-6,58,GOLD)+dot(-5,-11,47,INDIGO)+dot(-11,-20,34,NAVY,"none")
                +place(star(MILK),37,23,-5,.76)
                +path("M-90-34Q-125 12-53 42M90 27Q117-5 57-42","none",ORANGE,7))
    if key == "myth_koi":
        return (path("M47 3Q71-49 103-56L92-9L111 13Q85 39 47 3Z",RED)
                +path("M-38-32Q-24-77 30-57L15-25Z",ORANGE)
                +path("M-97 10Q-79-79 59-3Q-9 94-97 10Z",MILK)
                +path("M-89-11Q-70-38-42-31Q-40 5-67-1Z",RED,"none")
                +path("M12-20Q39 4 16 25Q-14 15-10-15Z",RED,"none")
                +dot(-67,11,6,INK)+path("M-31 9Q17 14-2 48Q-46 48-31 9Z",ORANGE))
    if key == "myth_fan":
        return (place(rect(-7,-15,14,112,6,COCOA)+oval(0,-11,76,57,MILK)
                      +oval(0,-11,64,47,"none",JADE,4)+path("M-54 14Q-9-4 36-45M-11-6L-22-29")
                      +place(flower(PINK),-22,-30,20,.44)+place(flower(RED),12,-27,5,.54)
                      +place(flower(PINK),32,-14,30,.37),-5,-16,35,.96)
                +place(leaf(),71,49,-15,.68))
    if key == "myth_gourd":
        return (path("M-8-55Q-8-90-38-72","none",JADE,10)+place(leaf(),-5,-46,100,.85)
                +path("M-22-12C-78-70 63-88 29-12C114 66-82 92-49 17Q-41-3-22-12Z",GOLD)
                +path("M-25-9Q0 0 28-10M26-6Q74-21 72-3Q64 14 26-6L84 24","none",RED,11)
                +place(flower(MILK),-3,26,8,.55))
    if key == "myth_crane":
        wing=path("M-4 22Q-72 21-105-62Q-65-55-27-36L8 5Z",MILK)
        return (wing+'<g transform="scale(-1 1)">'+wing+'</g>'
                +path("M-99-57L-68-51L-52-28L-77-31ZM99-57L68-51L52-28L77-31Z",NAVY)
                +path("M13 7Q6-28 10-36C3-73-45-79-48-44Q-19-45-21 10Q-56 55 54 43Z",MILK)
                +path("M-48-44L-77-34L-44-34Z",GOLD)+dot(-35,-48,5,INK)
                +oval(-22,-65,17,9,RED)+path("M4 45L24 61M22 45L43 55"))
    if key == "myth_jade":
        ear=oval(0,0,13,31,MILK)+oval(0,4,5,19,PINK,"none")
        return (place(ear,-61,-49,-17)+place(ear,-31,-50,12)+oval(-42,2,47,44,MILK)
                +dot(-55,-6,5,INK)+dot(-22,-6,5,INK)+oval(-38,9,5,4,PINK)
                +place(rect(-6,-35,13,94,5,COCOA)+rect(-33,-56,66,30,9,BLUSH),47,-9,-32)
                +path("M-1 10H92Q93 65 44 57Q-3 67-1 10Z",MINT)+oval(45,8,47,11,MILK)
                +oval(-29,41,19,16,MILK))
    if key == "myth_peak":
        scroll=rect(-88,-55,176,111,6,"#fff0c2")
        return (scroll+dot(37,-28,15,RED,"none")
                +path("M-73 29L-31-33L0 5L14-5L58 35H-73Z",MINT,JADE,4)
                +path("M-68 30Q-22 15-3-12L5-24L47 20L72 8V42H-70Z",JADE)
                +path("M-45 31H10M-13 21H25","none",ICE,5)
                +''.join(rect(x,-68,18,136,8,GOLD)+rect(x,-50,18,100,4,PLUM) for x in (-94,76)))
    if key == "myth_boat":
        return (path("M-61 19L-94-30Q-110-72-59-48L-35-72V-22L-13 9Z",MINT)
                +dot(-74,-31,8,MILK)+dot(-75,-32,3,INK)+path("M-94-15H-69")
                +rect(-22,-32,63,62,12,RED)+oval(9,-28,32,10,MILK)
                +path("M-84 3Q29 25 104-15L67 39H-58Z",GOLD)
                +path("M-55 13Q-37 38-12 17Q2 41 23 16Q51 35 69 6", "none",RED,5)
                +path("M-32 52L22-3M29 56L78-4","none",INK,9))
    if key == "myth_knot":
        knot="M0-30C-72-97 72-97 0-30L-34 0C-104-62-104 62-34 0L0 30C63 78-63 78 0 30L34 0C104 62 104-62 34 0Z"
        return (path(knot,"none",INK,22)+path(knot,"none",RED,13)
                +path("M-27-24L29 25M27-24L-29 25","none",PLUM,11)
                +place(rect(-17,-17,34,34,4,GOLD),angle=45)+dot(0,0,9,JADE)
                +path("M-63 16L-74 55H-51ZM63 16L74 55H51Z",RED)
                +dot(-63,16,9,GOLD)+dot(63,16,9,GOLD))
    if key == "myth_fox":
        tail=(path("M0 8Q-26-21 0-101Q26-24 0 8Z",MILK,INK,4)
              +path("M-10-63L0-95L10-63L0-53Z",RED,"none"))
        return (''.join(place(tail,0,25,i*22) for i in range(-4,5))
                +path("M-50 13L-49-35L-17-13H17L49-35L50 13Q0 91-50 13Z",MILK)
                +path("M-33 8L-17 12M33 8L17 12M0-4V-11","none",PLUM,7)
                +dot(0,29,4,INK))
    if key == "myth_dragon":
        return (path("M-14-40Q-3 52 41 31Q80 17 81-14L95-48L62-37Q47-30 52-3Q45 13 39-4Q41-62-14-40Z",JADE)
                +path("M20-37L30-52L43-32L56-39L51-15","none",GOLD,8)
                +path("M-65-32L-79-69L-56-54L-47-74L-38-34M-13-38L3-80L13-57L35-69L17-30",GOLD)
                +path("M-85-22L-101-48L-65-41Q-14-66 18-26L22 21L-32 41L-69 26Z",MINT)
                +dot(-64,-18,12,MILK)+dot(-15,-21,12,MILK)+dot(-63,-15,5,INK)+dot(-18,-18,5,INK)
                +rect(-82,-3,69,33,16,GOLD)+dot(-69,7,3,COCOA)+dot(-49,7,3,COCOA)
                +place(star(GOLD),-13,36,-12,.9)+place(star(MILK),89,-46,14,.56))
    raise KeyError(key)
