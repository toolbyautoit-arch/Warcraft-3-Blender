
import bpy


class WarCraft3Preferences(bpy.types.AddonPreferences):
    bl_idname = __package__ or 'io_scene_warcraft_3'
    resourceFolder: bpy.props.StringProperty(
        name='Resource',
        default='',
        subtype='DIR_PATH'
        )
    alternativeResourceFolder: bpy.props.StringProperty(
        name='Alternative Resource',
        default='',
        subtype='DIR_PATH'
        )
    textureExtension: bpy.props.StringProperty(
        name='Image Extension',
        default='png'
        )

    standardColorOnImport: bpy.props.BoolProperty(
        name='WC3 Standard Color Preview on Import',
        description='Enable Standard color preview by default for MDX and MDL imports',
        default=False
    )

    def draw(self, context):
        layout = self.layout
        layout.prop(self, 'resourceFolder')
        layout.prop(self, 'alternativeResourceFolder')
        layout.prop(self, 'textureExtension')
        layout.prop(self, 'standardColorOnImport')
