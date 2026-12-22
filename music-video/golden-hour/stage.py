"""The third comic panel without the hero, for its gold line-art preview: RES=960,540,8 python stage.py"""
from render_shot import *
def bare(w, h, spp):
    fr = SHOTS['p3'][0](w, h, spp)
    for o in bpy.data.objects:
        if o.name.startswith('H_'): o.hide_render = True
    return fr
SHOTS['p3e'] = (bare, 168, 169, 1); main('p3e')
