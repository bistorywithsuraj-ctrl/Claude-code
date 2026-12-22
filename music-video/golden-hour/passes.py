"""Two renders per frame: denoised beauty, plus a 1-sample hi-res data render (depth, normal, object id) for ink lines."""
import bpy, os, time
def setup():
    vl = bpy.context.view_layer; vl.use_pass_z = True; vl.use_pass_normal = True; vl.use_pass_object_index = True
def beauty(path, w, h, spp, bounces=3):
    sc = bpy.context.scene; r = sc.render; c = sc.cycles; vl = bpy.context.view_layer; vl.use_pass_z = vl.use_pass_normal = vl.use_pass_object_index = False; vl.use_pass_diffuse_color = True
    r.resolution_x, r.resolution_y = w, h; c.samples = spp; c.use_denoising = True; c.max_bounces = bounces; c.pixel_filter_type = 'BLACKMAN_HARRIS'; c.filter_width = 1.5; i = r.image_settings; i.media_type = 'MULTI_LAYER_IMAGE'; i.file_format = 'OPEN_EXR_MULTILAYER'; i.color_depth = '16'; i.exr_codec = 'ZIP'; r.filepath = path; t = time.time(); bpy.ops.render.render(write_still=True); return time.time() - t
def data(path, w, h):
    sc = bpy.context.scene; r = sc.render; c = sc.cycles; vl = bpy.context.view_layer; vl.use_pass_z = vl.use_pass_normal = vl.use_pass_object_index = True; vl.use_pass_diffuse_color = False
    r.resolution_x, r.resolution_y = w, h; c.samples = 1; c.use_denoising = False; c.max_bounces = 0; c.pixel_filter_type = 'BOX'; c.filter_width = .01; i = r.image_settings; i.media_type = 'MULTI_LAYER_IMAGE'; i.file_format = 'OPEN_EXR_MULTILAYER'; i.color_depth = '32'; i.exr_codec = 'NONE'; r.filepath = path; t = time.time(); bpy.ops.render.render(write_still=True); return time.time() - t
