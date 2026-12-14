"""Registered color profile operator is explicit, undoable and reversible."""
import os,sys,unittest
from unittest.mock import patch
from pathlib import Path
import bpy
ROOT=Path(os.environ.get('WC3_ADDON_ROOT',Path(__file__).resolve().parents[1]));sys.path.insert(0,str(ROOT))
import io_scene_warcraft_3 as addon
from io_scene_warcraft_3 import classes,importer

class ColorOperatorTests(unittest.TestCase):
 def test_import_standard_preview_is_opt_in_and_reversible(self):
  addon.register()
  self.addCleanup(addon.unregister)
  load=bpy.ops.warcraft_3.import_mdx
  props=load.get_rna_type().properties
  self.assertIn('standardColorPreview',props)
  self.assertFalse(props['standardColorPreview'].default)
  scene=bpy.context.scene
  before=(scene.view_settings.view_transform,scene.view_settings.exposure)
  bpy.ops.mesh.primitive_plane_add()
  mat=bpy.data.materials.new('ImportPreview');mat['wc3_filter_mode']=0
  bpy.context.object.data.materials.append(mat)
  with patch('io_scene_warcraft_3.parser.load_mdx'):
   self.assertEqual(load(),{'FINISHED'})
   self.assertFalse(scene.get('wc3_color_preview'))
   self.assertEqual(load(standardColorPreview=True),{'FINISHED'})
   self.assertTrue(scene.get('wc3_color_preview'))
   self.assertEqual(scene.view_settings.view_transform,'Standard')
   self.assertEqual(load(standardColorPreview=False),{'FINISHED'})
   self.assertTrue(scene.get('wc3_color_preview'))
  self.assertEqual(bpy.ops.warcraft_3.color_preview(enabled=False),{'FINISHED'})
  self.assertEqual((scene.view_settings.view_transform,scene.view_settings.exposure),before)

 def test_import_uses_standard_color_preference_unless_overridden(self):
  addon.register()
  self.addCleanup(addon.unregister)
  addons=bpy.context.preferences.addons
  entry=addons.new();entry.module=addon.__name__
  self.addCleanup(addons.remove,entry)
  prefs=entry.preferences
  self.assertIn('standardColorOnImport',prefs.bl_rna.properties)
  self.assertFalse(prefs.standardColorOnImport)
  scene=bpy.context.scene
  load=bpy.ops.warcraft_3.import_mdx
  self.addCleanup(bpy.ops.warcraft_3.color_preview,enabled=False)
  with patch('io_scene_warcraft_3.parser.load_mdx'):
   self.assertEqual(load(),{'FINISHED'})
   self.assertFalse(scene.get('wc3_color_preview'))
   prefs.standardColorOnImport=True
   self.assertEqual(load(standardColorPreview=False),{'FINISHED'})
   self.assertFalse(scene.get('wc3_color_preview'))
   self.assertEqual(load(),{'FINISHED'})
   self.assertTrue(scene.get('wc3_color_preview'))
   self.assertEqual(scene.view_settings.view_transform,'Standard')

 def test_register_toggle_restore_unregister(self):
  addon.register()
  try:
   self.assertTrue(hasattr(bpy.types,'WARCRAFT_3_OT_color_preview'),'color preview is not registered')
   bpy.ops.mesh.primitive_plane_add();obj=bpy.context.object
   source=classes.WarCraft3Material();layer=classes.WarCraft3Layer();layer.filter_mode=0;layer.shading_flags=1;source.layers=[layer]
   img=bpy.data.images.new('ColorOperatorImage',2,2);obj.data.materials.append(importer.create_warcraft3_material(source,0,[img]))
   s=bpy.context.scene;before=(s.view_settings.view_transform,s.view_settings.exposure)
   self.assertIn('Standard',bpy.types.WARCRAFT_3_OT_color_preview.bl_label)
   self.assertEqual(bpy.ops.warcraft_3.color_preview(enabled=True),{'FINISHED'})
   self.assertEqual(s.view_settings.view_transform,'Standard');self.assertTrue(s.get('wc3_color_preview'))
   self.assertEqual(bpy.ops.warcraft_3.color_preview(enabled=False),{'FINISHED'})
   self.assertEqual((s.view_settings.view_transform,s.view_settings.exposure),before)
  finally:addon.unregister()
  self.assertFalse(hasattr(bpy.types,'WARCRAFT_3_OT_color_preview'))

if __name__=='__main__':
 result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(ColorOperatorTests))
 if not result.wasSuccessful():raise SystemExit(1)
