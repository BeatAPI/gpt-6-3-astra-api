"""Run inside Blender using the factory scene and its camera/light."""
import sys
import bpy

directory, exposure = sys.argv[sys.argv.index("--") + 1:]
scene = bpy.context.scene
cube = bpy.data.objects["Cube"]
bevel = cube.modifiers.new("Beveled edges", "BEVEL")
bevel.width, bevel.segments = 0.15, 4
cube.keyframe_insert(data_path="rotation_euler", frame=1)
cube.rotation_euler.z = 1.57
cube.keyframe_insert(data_path="rotation_euler", frame=48)
scene.frame_end = 48
scene.render.fps = 24
scene.render.resolution_x, scene.render.resolution_y = 640, 360
scene.render.resolution_percentage = 100
scene.view_settings.exposure = float(exposure)
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = directory + "/"
bpy.ops.render.render(animation=True)
