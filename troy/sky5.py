"""Sky, sun and air of film 5. sky5(name) sets the light of one hour of the day, air5(camera, name) puts soft haze between near and far."""
from land5 import *
# name: sky picture, turn, how strong it lights, how strong it shows, tint, colour strength, sun goes to, sun power, sun colour, sun size, haze colour, haze strength, exposure
SKY5 = dict(
    day=("kloofendal_48d_partly_cloudy_puresky", 1.2, .55, .62, (.92, .98, 1, 1), 1.25, (.52, .62, -.60), 5.2, (1, .93, .80), .6, (.66, .80, .95), .50, 0.),
    gold=("qwantani_late_afternoon_puresky", 0., .50, .62, (1, .94, .88, 1), 1.2, (.80, .42, -.30), 5.0, (1, .76, .46), .8, (.96, .76, .56), .55, 0.),
    eve=("belfast_sunset_puresky", 2.4, .42, .60, (1, .90, .92, 1), 1.15, (.86, .30, -.16), 3.6, (1, .56, .28), 1.2, (.92, .58, .48), .60, .1),
    dusk=("qwantani_dusk_2_puresky", .6, .30, .45, (.82, .88, 1, 1), 1.1, (.5, .6, -.5), .35, (.55, .70, 1), 2.5, (.30, .36, .58), .55, .2),
    night=("qwantani_night_puresky", 0., 1.2, 2.2, (.62, .76, 1, 1), 1.0, (-.45, .55, -.62), .62, (.58, .74, 1), 1.0, (.05, .085, .17), .55, .4),
    dawn=("kloppenheim_06_puresky", .5, .55, .75, (1, .92, .90, 1), .9, (-.80, .40, -.26), 2.6, (1, .80, .64), 1.5, (.86, .80, .82), .75, 0.))
def sky5(name, **k):
    h, rot, li, sh, tint, sat, to, W, col, ang, *_ = SKY5[name]; w = world(h, rot=rot, light=li, show=sh, res="4k", tint=tint, sat=sat); s = sun(k.get("to", to), W, col, ang); bpy.context.scene.view_settings.exposure = SKY5[name][12]; bpy.context.scene.view_settings.look = "AgX - High Contrast"; return w, s
def air5(M, name, k=1., L=(190, 330, 620, 1250, 2300)):   # thin sheets of haze, far away more and more
    from stage import fog; c, q = SKY5[name][10], SKY5[name][11] * k; fog(M, list(zip(L, (.10 * q, .18 * q, .30 * q, .42 * q, .50 * q))), c, clear_=.75)
