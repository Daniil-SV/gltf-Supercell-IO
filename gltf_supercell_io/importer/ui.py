from typing import Any, cast

from bpy.props import (
    BoolProperty,
    CollectionProperty,
    EnumProperty,
    FloatProperty,
    StringProperty,
)
from bpy.types import Context, PropertyGroup, UILayout

from ..com import glTF_extension_name
from ..com.shader_presets import ShaderPresetType

fps_source_items = (
    (
        "SEQUENCE",
        "Sequence",
        "The sequence frame rate matches the original frame rate",
        "ACTION",
        0,
    ),
    (
        "SCENE",
        "Scene",
        "The sequence is resampled to the frame rate of the scene",
        "SCENE_DATA",
        1,
    ),
    ("CUSTOM", "Custom", "The sequence is resampled to a custom frame rate", 2),
)


class glTFSupercellTextureOverride(PropertyGroup):
    name: StringProperty(description="Name of overridable texture e.g diffuseTex2D")
    path: StringProperty(description="Texture path to override with")


class glTFSupercellImporterProperties(PropertyGroup):
    single_skeleton: BoolProperty(
        name="Import as single skeleton",
        description="Imports whole scene under a single armature. Useful for characters with many parts.",
        default=True,
    )

    better_settings: BoolProperty(
        name="Custom glTF importer settings",
        description='Sets some importer settings to better values for Supercell models.\nCurrently this is:\n   -Disable bone shapes\n   -Set bone heuristics to "Blender" for better re-exporting\n   -Merge vertices, to avoid UV map seams on model\n   -Disable original bind pose guess to avoid some models damaging',
        default=True,
    )

    shader_preset: EnumProperty(
        name="Material preset",
        description="Select shader preset for imported material",
        items=[
            (
                "None",
                "None",
                "Do not import Supercell materials. glTF importer will handle materials on its own.",
            ),
            (
                str(ShaderPresetType.CLASH_MINI),
                "Clash Mini",
                "Use Clash Mini uber_pbr materials",
            ),
            (str(ShaderPresetType.UNLIT), "Unlit", "Use unlit materials"),
            (
                str(ShaderPresetType.BRAWL_STARS),
                "Brawl Stars",
                "Use modern Brawl Stars shader",
            ),
            (
                str(ShaderPresetType.BRAWL_STARS_LEGACY),
                "Legacy Brawl Stars",
                "Use older version of Brawl Stars materials",
            ),
            (
                str(ShaderPresetType.BSDF),
                "Principled BSDF",
                "Use default Blender shader for materials. Take note that most of SC materials data will be lost.",
            ),
        ],
        default=str(ShaderPresetType.UNLIT),
    )

    adjust_colorspace: BoolProperty(
        name="Adjust color space",
        description="Configures color space required for correct display of SC shaders",
        default=True,
    )

    fps_source: EnumProperty(name="FPS Source", items=fps_source_items)
    fps_custom: FloatProperty(
        default=30.0,
        name="Custom FPS",
        description="The frame rate to which the imported sequences will be resampled to",
        options=set(),
        min=1.0,
        soft_min=1.0,
        soft_max=60.0,
        step=100,
    )

    texture_override: CollectionProperty(
        type=glTFSupercellTextureOverride,
        description="An array of key/value-like objects that can be used using script to override some sc materials inputs (like skins.csv from Brawl Stars)",
    )

    material_override: StringProperty(
        name="Materials file",
        description="Path to external .glb/.scw material file to override materials from",
        default="",
    )

    apply_animation: BoolProperty(
        name="Apply animation",
        description="If imported file is pure animation, and there is an active skeleton in the scene, then this animation is automatically applied to that skeleton",
        default=True,
    )

    setup_timeline: BoolProperty(
        name="Setup timeline",
        description="Sets scene start and end frame if the file is a SCW or glTF and has Odin animation",
        default=True,
    )

    importing_scw: BoolProperty()


def draw_import(context: Context, layout: UILayout):
    if not context.scene:
        return

    header, body = layout.panel(glTF_extension_name, default_closed=False)
    header.label(text="Supercell")
    header.use_property_split = False

    props = cast(
        "glTFSupercellImporterProperties",
        cast(Any, context.scene).glTFSupercellImporterProperties,
    )
    if body is None:
        return

    body.prop(props, "shader_preset")
    body.prop(props, "fps_source")
    if props.fps_source == "CUSTOM":
        body.prop(props, "fps_custom")
    body.prop(props, "material_override")

    body.prop(props, "single_skeleton")
    body.prop(props, "better_settings")
    body.prop(props, "adjust_colorspace")
    body.prop(props, "apply_animation")
    body.prop(props, "setup_timeline")
