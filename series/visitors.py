# MiaoBreak · Jeffry＆Lumos
"""Series 2 artwork. Shared faces line up with the blink layer in every client."""
from costumes import (BLUE, COCOA, GOLD, INK, LEAF, LILAC, MILK, MINT, NAVY, ORANGE, PINK,
                      RED, dot, face, flower, hat, heart, oval, path, place, rect, star, waving_paw)
from series import grove, studio, town, voyage

artists = {key: artist for artist in (grove, town, studio, voyage) for key in artist.outfits}
SPARK = path("M0-26Q3-3 21 0Q3 3 0 26Q-3 3-21 0Q-3-3 0-26Z", MILK, "none")


def emblem(theme):
    """A floating pin that connects the ten cats on a page, even at thumbnail size."""
    if theme == "grove":
        return (rect(-13,-9,26,42,10,MILK,INK,4)
                +path("M-34 4Q-34-33 0-34Q32-34 36 4Z",RED,INK,4)
                +dot(-12,-13,7,MILK,"none")+dot(11,-19,6,MILK,"none"))
    if theme == "tide":
        return (dot(4,-5,26,"#95eef9",NAVY,4)+dot(-4,-13,9,MILK,"none")
                +dot(-20,22,12,MINT,NAVY,3)+dot(-22,19,4,MILK,"none"))
    if theme == "sky":
        return (dot(14,-11,21,GOLD,INK,4)
                +path("M-25 22C-48 20-39-7-24-6Q-6-38 14-7C41-14 44 18 24 22Z",MILK,NAVY,4))
    if theme == "bloom":
        return (place(rect(-36,-23,72,48,6,MILK,INK,4)+path("M-33-18L0 6L33-18","none",COCOA,4)
                      +place(heart(PINK),0,1,0,.4),angle=-18))
    if theme == "bake":
        return dot(0,0,33,"#ffca78",INK,5)+''.join(
            dot(x,y,6,COCOA,"none") for x,y in ((-12,-15),(11,-8),(-15,7),(6,16)))
    if theme == "ice":
        return ''.join(place(path("M-30 0H30M-14-8L-22 0L-14 8M14-8L22 0L14 8","none",c,s),
                             angle=a) for c,s in ((NAVY,10),(MILK,5)) for a in (0,60,120))
    if theme == "market":
        return (path("M0 19V44","none",GOLD,7)+oval(0,0,28,30,RED,INK,4)
                +oval(0,0,14,29,"none",GOLD,4)+rect(-14,-34,28,9,4,GOLD,INK,3)
                +rect(-14,24,28,9,4,GOLD,INK,3))
    if theme == "toy":
        return (path("M-10 2L-25-23L-9-29L0-6L16-31L29-23L12 2Z",PINK,INK,4)
                +rect(-30,-4,60,37,4,MINT,INK,4)+rect(-34,-9,68,13,3,GOLD,INK,4)
                +rect(-6,-9,12,42,1,PINK,INK,3))
    if theme == "band":
        return (path("M-17 19V-21L27-31V7H18V-16L-8-10V19Z",GOLD,INK,4)
                +oval(-20,19,14,11,PINK,INK,4)+oval(15,8,14,11,BLUE,INK,4))
    if theme == "craft":
        return (dot(0,0,31,PINK,INK,4)+dot(0,0,23,"none",MILK,3)
                +path("M-9-9L9 9M9-9L-9 9","none",INK,6))
    if theme == "paper":
        return (path("M-35-10L37-32L7 32L-7 10L-20 18L-19-1Z",MILK,INK,4)
                +path("M-19-1L35-30L-7 10L-20 18Z",BLUE,INK,3))
    if theme == "film":
        return (rect(-35,-26,70,54,6,NAVY,INK,4)+rect(-26,-14,52,29,4,MILK,"none")
                +path("M-6-9L10 0L-6 10Z",RED,"none")+''.join(
                    rect(x,y,9,5,1,MILK,"none") for x in (-25,-9,8,20) for y in (-22,19)))
    if theme == "cosmo":
        return (dot(0,0,26,LILAC,INK,4)+path("M-25-6C-94 39 87 17 26-11","none",INK,10)
                +path("M-25-6C-94 39 87 17 26-11","none",GOLD,5)+dot(-6,-12,6,MILK,"none"))
    if theme == "myth":
        return (path("M-37 22C-67-2-30-33-11-14C6-51 59-22 37 5L12 24Z",MILK,INK,4)
                +path("M-37 21H19Q46 24 53 8M-28 6Q-28-6-14 4Q-9 12-21 21","none","#269689",5))
    raise KeyError(theme)


def mirrored(shape):
    return '<g transform="translate(800 0) scale(-1 1)">'+shape+'</g>'


def tail(coat):
    fur, stripe = ((ORANGE,"#dc783f"),(NAVY,MILK),("#bfcfdb","#7b8ea5"),(MILK,ORANGE),
                   (MILK,"#ffa98f"),("#dbcbfa",LILAC),("#986249","#f3c385"))[coat]
    curve = "M305 392C174 429 118 380 123 308Q125 261 161 279"
    return (path(curve,"none",INK,64)+path(curve,"none",fur,50)
            +path("M126 314L121 314M144 361L140 365M196 391L195 395","none",stripe,44)
            +path("M144 261L159 264","none",MILK,6))


def wings():
    # Extra gold-edged feathers for the last slot of each new page.
    side = (path("M251 364Q97 373 49 186Q132 237 220 232L302 349Z",GOLD,INK,6)
            +path("M251 348Q113 348 73 215Q121 245 208 245L277 337Z",MILK,ORANGE,4)
            +path("M105 260Q158 277 191 267M129 293Q165 303 187 296","none",GOLD,7))
    return side+mirrored(side)


def portrait(key, rare):
    art = artists[key]
    coat, style, a, b, pose = art.outfits[key]
    badge = emblem(key.split("_",1)[0])
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="800" height="460" '
             'viewBox="0 0 800 460" stroke-linecap="round" stroke-linejoin="round">']
    parts.extend((place(SPARK,86,168,0,.86),place(SPARK,169,97,0,.60),place(SPARK,716,115),
                  place(SPARK,644,202,0,.72)))
    if rare:
        parts += [wings(), place(badge,123,111,-16,1.3),place(badge,677,111,16,1.3),
                  place(star(GOLD),62,66,-10,.65),place(star(GOLD),738,66,10,.65)]
    else:
        plume=tail(coat)
        parts += [plume if pose==2 else mirrored(plume),
                  place(badge,125,115,-16,1.1),place(badge,669,148,17,.8)]
    parts += [path("M227 415Q224 298 400 315Q561 298 577 415Z",a),
              path("M250 330L400 382L550 330L520 415H280Z",b), face(coat,pose)]
    angle = -6 if style in ("beret","cap","pilot","witch","brim") else 0
    parts.append(place(hat(style,a,b),400,126,angle))
    if pose:
        wave = place(waving_paw(),165,337,-16,1.03)
        parts.append(wave if pose==1 else mirrored(wave))
    parts.append(path("M0 460Q75 386 401 399Q725 386 800 460Z","#fffdf7","none"))
    center = (400,453,347)[pose]
    parts.append(place(art.prop(key),center,377,(0,6,-6)[pose],.92))
    paw = oval(0,0,54,39,MILK,INK,7)+path("M-16 37V22M16 37V22","none",INK,5)
    if pose != 1:
        parts.append(place(paw,center-113,399,-7))
    if pose != 2:
        parts.append(place(paw,center+113,399,7))
    parts.append('</svg>')
    return ''.join(parts).encode()
