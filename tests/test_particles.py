"""WC3 PRE2 regression tests in real Blender (no external fixtures required).
blender --background --python-exit-code 1 --python tests/test_particles.py
"""
import importlib
import math
import os
import struct
import sys
import unittest
from types import SimpleNamespace

import bpy
from mathutils import Quaternion, Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from io_scene_warcraft_3 import classes, importer, parser, mdl


def source(rate=60, lifetime=.5, mode=1):
    m = classes.WarCraft3Model()
    m.name = 'ParticleTest'
    e = classes.WarCraft3ParticleEmitter2()
    e.node = classes.WarCraft3Node()
    e.node.id, e.node.name = 0, 'star'
    e.width, e.length = 150, 70
    e.speed, e.gravity, e.latitude = 30, 100, 50
    e.life_span, e.emission_rate, e.filter_mode = lifetime, rate, mode
    e.rows, e.columns = 2, 2
    e.segment_scaling = (1, 12, 1)
    e.head_life_uv = (0, 1, 1)
    e.head_decay_uv = (2, 3, 1)
    e.texture_id = 0
    m.nodes, m.particle_emitters_2 = [e], [e]
    m.sequences = [SimpleNamespace(interval_start=333, interval_end=2333)]
    return m, e


def build(rate=60, lifetime=.5, mode=1):
    model, e = source(rate, lifetime, mode)
    arm, names = importer.create_armature_object(model, [], 1.0)
    arm.scale = (.03,) * 3
    image = bpy.data.images.new('ParticleTestImage', width=2, height=2, alpha=True)
    image.pixels[:] = [1, .5, .1, 1] * 4
    objs = importer.create_particle_emitter_systems(model, arm, names, [image], .03)
    return objs[0], e


class ParticleTests(unittest.TestCase):
    def setUp(self):
        if bpy.context.object and bpy.context.object.mode != 'OBJECT':
            bpy.ops.object.mode_set(mode='OBJECT')
        bpy.ops.object.select_all(action='SELECT')
        bpy.ops.object.delete(use_global=False)
        bpy.context.scene.render.fps = 24
        bpy.context.scene.frame_set(0)

    def test_spawn_rectangle_density_and_lifetime_use_authored_units(self):
        obj, e = build()
        settings = obj.particle_systems[0].settings
        self.assertEqual(len(obj.data.polygons), 1, 'FACE emission needs an actual rectangle')
        xs = [v.co.x for v in obj.data.vertices]
        ys = [v.co.y for v in obj.data.vertices]
        self.assertAlmostEqual(max(xs)-min(xs), e.length)
        self.assertAlmostEqual(max(ys)-min(ys), e.width)
        self.assertAlmostEqual(settings.lifetime, e.life_span * 24)
        duration = (settings.frame_end-settings.frame_start)/24
        self.assertAlmostEqual(settings.count/duration, e.emission_rate, delta=1)
        self.assertAlmostEqual(settings.normal_factor, .9, delta=1e-6)
        self.assertIn('wc3_preview_object', obj)

    def test_zero_emission_and_short_life_not_clamped_to_visible_defaults(self):
        obj, _ = build(rate=0, lifetime=.01)
        settings = obj.particle_systems[0].settings
        self.assertEqual(settings.count, 0)
        # Blender's native solver has a one-frame minimum; original seconds stay in metadata.
        self.assertAlmostEqual(settings.lifetime, 1.0, delta=1e-6)
        self.assertAlmostEqual(obj['wc3_life_span'], .01)

    def test_preview_uses_life_size_uv_and_camera_facing_heads(self):
        particles = importlib.import_module('io_scene_warcraft_3.particles')
        obj, _ = build()
        scene = bpy.context.scene
        for f in range(21):
            scene.frame_set(f)
        rotation = Quaternion((0, 0, 1), .7) @ Quaternion((1, 0, 0), .8)
        particles.update_scene(scene, view_rotation=rotation)
        preview = bpy.data.objects[obj['wc3_preview_object']]
        self.assertGreater(len(preview.data.polygons), 4)
        normal = Vector((0, 0, 1))
        normal.rotate(rotation)
        preview.data.update()
        for poly in preview.data.polygons:
            self.assertGreater(abs(poly.normal.dot(normal)), .9999)
        # Native instances must not also draw over the evaluated billboard mesh.
        self.assertEqual(obj.particle_systems[0].settings.render_type, 'NONE')
        self.assertTrue(preview.data.color_attributes.get('WC3ParticleColor'))
        self.assertTrue(preview.data.uv_layers.active)
        self.assertAlmostEqual(particles.segment_value((1, 12, 1), .5, .5), 11.945, delta=1e-6)
        self.assertAlmostEqual(particles.segment_value((1, 12, 1), .5, .25), 6.5)
        self.assertEqual(particles.atlas_cell(.25, .5, (0,1,1), (2,3,1), 4), 1)
        self.assertEqual(particles.atlas_cell(.75, .5, (0,1,1), (2,3,1), 4), 3)
        self.assertEqual(particles.atlas_cell(1, .5, (0,1,1), (2,3,1), 4), 3)
        self.assertEqual(particles.atlas_cell(.9, .5, (0,1,1), (3,2,1), 4), 2)

    def test_tail_width_when_view_aligned(self):
        from io_scene_warcraft_3 import particles
        obj, _ = build()
        obj['wc3_head_or_tail'] = 1
        obj['wc3_tail_length'] = 1.0
        scene = bpy.context.scene
        scene.frame_set(5)
        particles.update_scene(scene, view_rotation=Quaternion())
        sim = particles._STATES[(scene.as_pointer(), obj.as_pointer())]
        self.assertTrue(sim.alive)
        mesh = bpy.data.objects[obj['wc3_preview_object']].data
        for velocity, angle, axis in [((0, 0, -10), .0005, (-1, 0, 0)),
                                      ((10, 0, 0), math.pi/2, (0, 1, 0)),
                                      ((0, 0, 10), .002, (0, 1, 0))]:
            with self.subTest(angle=angle):
                for particle in sim.alive:
                    particle['velocity'] = Vector(velocity)
                particles.update_scene(scene, view_rotation=Quaternion((0, 1, 0), angle))
                edge = mesh.vertices[1].co - mesh.vertices[0].co
                self.assertGreater(edge.normalized().dot(Vector(axis)), .9999)
                offset = mesh.vertices[3].co - mesh.vertices[0].co
                self.assertLess((offset + Vector(velocity)).length, 1e-5)

        for particle in sim.alive:
            particle['velocity'] = Vector((.0005, 0, 0))
        particles.update_scene(scene, view_rotation=Quaternion())
        self.assertEqual(len(mesh.vertices), 0)

    def test_additive_discard_uses_combined_alpha_and_keeps_equality(self):
        from io_scene_warcraft_3 import particles
        _, emitter = source(mode=1)
        image = importer.create_solid_color_image('cutoff', (1, 1, 1, 1))
        nodes = particles._new_material(emitter, image, 0).node_tree.nodes
        strength = next(n for n in nodes if n.type == 'EMISSION').inputs['Strength']

        # Follow the actual Blender links, using float32 like shader sockets.
        def f32(x):
            return struct.unpack('f', struct.pack('f', x))[0]

        def value(socket):
            if not socket.is_linked:
                return socket.default_value
            output = socket.links[0].from_socket
            node = output.node
            if node.type in ('TEX_IMAGE', 'VERTEX_COLOR'):
                self.assertEqual(output.name, 'Alpha')
                return texture if node.type == 'TEX_IMAGE' else .5
            self.assertEqual(node.type, 'MATH')
            a, b = value(node.inputs[0]), value(node.inputs[1])
            return f32({'MULTIPLY': a*b, 'SUBTRACT': a-b, 'LESS_THAN': a < b}[node.operation])

        for level in (3, 4, 5, 100):
            texture = f32(2 * level / 255)
            self.assertEqual(value(strength), 0 if level < 4 else texture * .5)

        for emitter.filter_mode in (0, 2, 3, 4):
            nodes = particles._new_material(emitter, image, 0).node_tree.nodes
            self.assertFalse(any(n.type == 'MATH' and n.operation == 'LESS_THAN'
                                 and n.inputs[1].default_value == f32(4 / 255) for n in nodes))

    def test_only_missing_additive_texture_gets_transparent_preview(self):
        from io_scene_warcraft_3 import particles
        _, emitter = source()
        missing = importer.create_solid_color_image('star_placeholder', (.5, .5, .5, 1))
        real = importer.create_solid_color_image('star', (1, .5, .1, 1))

        def preview_image(image):
            mat = particles._new_material(emitter, image, 0)
            return next(n.image for n in mat.node_tree.nodes if n.type == 'TEX_IMAGE')

        self.assertEqual(preview_image(real), real)
        self.assertEqual(max(preview_image(missing).pixels[:]), 0)
        self.assertEqual(missing.pixels[3], 1)
        emitter.filter_mode = 0
        self.assertEqual(preview_image(missing), missing)

    def test_pre2_filter_mapping_is_not_geoset_mapping(self):
        particles = importlib.import_module('io_scene_warcraft_3.particles')
        self.assertEqual([particles.material_filter_mode(i) for i in range(5)], [2, 3, 5, 6, 1])
        obj, _ = build(mode=3)
        mat = bpy.data.objects[obj['wc3_preview_object']].data.materials[0]
        self.assertEqual(mat['wc3_blend_family'], 'modulate_2x')
        self.assertFalse(any(n.type=='ADD_SHADER' for n in mat.node_tree.nodes))

    def test_second_scene_has_its_own_linked_particle_collections(self):
        first, _ = build()
        original = bpy.context.scene
        other = bpy.data.scenes.new('ParticleTestOther')
        bpy.context.window.scene = other
        try:
            second, _ = build()
            self.assertIn(second.name, other.objects)
            self.assertNotIn(first.name, other.objects)
            self.assertIn(first['wc3_preview_object'], original.objects)
            self.assertIn(second['wc3_preview_object'], other.objects)
        finally:
            bpy.context.window.scene = original
            bpy.data.scenes.remove(other)

    def test_mdx_keeps_uv_intervals_instead_of_skipping_48_bytes(self):
        # Full minimal PRE2 record: inclusive node, eight floats, mode/grid/head,
        # segment fields, four intervals, texture/squirt/priority/replaceable.
        node = struct.pack('<I80sIII', 96, b'test', 0, 0xffffffff, 0)
        fields = struct.pack('<8f4I2f9f3B3f', 0,0,0,0,.5,60,70,150,
                             1,2,2,0, 0,.5, *([1.0]*9),255,255,255,1,12,1)
        uv = struct.pack('<12I', 0,1,1, 2,3,1, 3,2,1, 1,0,1)
        suffix = struct.pack('<iIiI', 0,0,0,0)
        record = node+fields+uv+suffix
        model = classes.WarCraft3Model()
        parser.parse_particle_emitters_2(struct.pack('<I', len(record)+4)+record, model)
        e = model.particle_emitters_2[0]
        self.assertEqual(getattr(e,'head_life_uv',None), (0,1,1))
        self.assertEqual(getattr(e,'head_decay_uv',None), (2,3,1))
        self.assertEqual(getattr(e,'tail_life_uv',None), (3,2,1))
        self.assertEqual(getattr(e,'tail_decay_uv',None), (1,0,1))

    def test_mdl_keeps_same_uv_intervals(self):
        model = mdl.parse_mdl('Version { FormatVersion 800 } Model "UV" {} '
                              'ParticleEmitter2 "star" { ObjectId 0, Additive, '
                              'HeadLifeSpanUVAnim { 0, 1, 1 }, HeadDecayUVAnim { 2, 3, 1 }, '
                              'TailLifeSpanUVAnim { 3, 2, 1 }, TailDecayUVAnim { 1, 0, 1 }, }')
        e = model.particle_emitters_2[0]
        self.assertEqual(getattr(e,'head_life_uv',None), (0,1,1))
        self.assertEqual(getattr(e,'head_decay_uv',None), (2,3,1))
        self.assertEqual(getattr(e,'tail_life_uv',None), (3,2,1))
        self.assertEqual(getattr(e,'tail_decay_uv',None), (1,0,1))


if __name__ == '__main__':
    unittest.main(argv=[sys.argv[0]])
