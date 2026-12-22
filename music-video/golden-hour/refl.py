from shots import *
fr = refl(420, 320, 6); r = bpy.context.scene.render.image_settings; r.file_format = 'OPEN_EXR'; r.color_depth = '16'; os.makedirs('refl', exist_ok=True)
for f in range(0, 24, 2): fr(f); render(f'refl/{f:04d}.exr')
print('refl done')
