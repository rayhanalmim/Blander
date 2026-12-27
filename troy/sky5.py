"""Sky, sun and air of film 5. sky5(name) sets the light of one hour of the day, air5(camera, name) puts soft haze between near and far."""
from land5 import *
# name: sky picture, turn, how strong it lights, how strong it shows, tint, colour strength, sun goes to, sun power, sun colour, sun size, haze colour, haze strength, exposure
SKY5 = dict(
    day=("sunflowers_puresky", 1.2, .85, .85, (.94, .98, 1, 1), 1.35, (.52, .62, -.60), 4.6, (1, .92, .78), .6, (.66, .80, .95), .30, -.38),
    gold=("evening_road_01_puresky", 0., .38, .46, (1, .93, .84, 1), 1.45, (.80, .42, -.30), 5.0, (1, .76, .46), .8, (.98, .74, .50), .28, 0.),
    eve=("citrus_orchard_road_puresky", 2.4, .28, .55, (1, .86, .86, 1), 1.55, (.86, .30, -.16), 3.6, (1, .56, .28), 1.2, (.92, .55, .48), .32, .1),
    fire=("citrus_orchard_road_puresky", 0., .42, .95, (1, .78, .64, 1), 2.1, (.62, -.60, -.19), 6.5, (1, .50, .20), 1.0, (1., .56, .34), .34, .15),   # the sun goes down behind the city: glowing edges, long shadows
    dusk=("qwantani_dusk_2_puresky", .6, .30, .45, (.82, .88, 1, 1), 1.1, (.5, .6, -.5), .35, (.55, .70, 1), 2.5, (.30, .36, .58), .55, .2),
    night=("qwantani_night_puresky", 0., 1.2, 2.2, (.62, .76, 1, 1), 1.0, (-.45, .55, -.62), .62, (.58, .74, 1), 1.0, (.05, .085, .17), .55, .4),
    dawn=("kloppenheim_06_puresky", .5, .38, .55, (1, .94, .90, 1), 1.25, (-.80, .40, -.26), 2.6, (1, .80, .64), 1.5, (.86, .80, .82), .45, 0.))
SUNAT = dict(sunflowers_puresky=216, evening_road_01_puresky=214, citrus_orchard_road_puresky=209, kloppenheim_06_puresky=221, qwantani_dusk_2_puresky=218, qwantani_night_puresky=282)   # where the sun stands in the sky picture (degrees)
def sky5(name, **k):
    h, rot, li, sh, tint, sat, to, W, col, ang, *_ = SKY5[name]; to = k.get("to", to); rot = math.pi - math.radians(SUNAT[h]) - math.atan2(-to[1], -to[0]) if h in SUNAT else rot; w = world(h, rot=rot, light=li, show=sh, res="4k", tint=tint, sat=sat); s = sun(k.get("to", to), W, col, ang); bpy.context.scene.view_settings.exposure = SKY5[name][12]; bpy.context.scene.view_settings.look = "AgX - High Contrast"; return w, s
def air5(M, name, k=1., L=(190, 330, 620, 1250, 2300)):   # thin sheets of haze, far away more and more
    from stage import fog; c, q = SKY5[name][10], SKY5[name][11] * k; fog(M, list(zip(L, (.10 * q, .18 * q, .30 * q, .42 * q, .50 * q))), c, clear_=.75)
