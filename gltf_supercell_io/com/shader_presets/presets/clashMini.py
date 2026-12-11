"""Clash Mini uber_pbr material preview and property mapping."""
import bpy

from ..descriptor import ShaderPresetDescriptor


# Keep these indices stable: saved node instances retain their socket values.
CONSTANT_MAP = {7: "DIFFUSE", 8: "NORMAL"}


class ClashMini(ShaderPresetDescriptor):
    shader_idname = "ScClashMiniShader"
    shader_label = "Clash Mini Shader"

    @staticmethod
    def create_tree():
        tree = bpy.data.node_groups.new(ClashMini.shader_idname, "ShaderNodeTree")
        for name, kind, default in (
            ("Diffuse", "NodeSocketColor", (1, 1, 1, 1)),
            ("Opacity", "NodeSocketFloat", 1.0),
            ("Metalness", "NodeSocketFloat", 0.0),
            ("Roughness", "NodeSocketFloat", 0.5),
            ("Normal", "NodeSocketColor", (0.5, 0.5, 1, 1)),
            ("Emission", "NodeSocketColor", (0, 0, 0, 1)),
            ("Emission Strength", "NodeSocketFloat", 0.0),
            ("DIFFUSE", "NodeSocketBool", True),
            ("NORMAL", "NodeSocketBool", False),
            ("OPACITY", "NodeSocketBool", False),
        ):
            socket = tree.interface.new_socket(
                name=name, in_out="INPUT", socket_type=kind
            )
            socket.default_value = default
            if name == "Opacity":
                socket.subtype = "FACTOR"
                socket.min_value = 0.0
                socket.max_value = 1.0
        tree.interface.new_socket(
            name="Shader", in_out="OUTPUT", socket_type="NodeSocketShader"
        )
        source = tree.nodes.new("NodeGroupInput")
        output = tree.nodes.new("NodeGroupOutput")
        bsdf = tree.nodes.new("ShaderNodeBsdfPrincipled")
        for name, target in (
            ("Metalness", "Metallic"),
            ("Roughness", "Roughness"),
            ("Emission", "Emission Color"),
            ("Emission Strength", "Emission Strength"),
        ):
            tree.links.new(source.outputs[name], bsdf.inputs[target])
        diffuse = tree.nodes.new("ShaderNodeMixRGB")
        diffuse.inputs[1].default_value = (1, 1, 1, 1)
        tree.links.new(source.outputs["DIFFUSE"], diffuse.inputs[0])
        tree.links.new(source.outputs["Diffuse"], diffuse.inputs[2])
        tree.links.new(diffuse.outputs[0], bsdf.inputs["Base Color"])
        opacity = tree.nodes.new("ShaderNodeMixRGB")
        opacity.inputs[1].default_value = (1, 1, 1, 1)
        tree.links.new(source.outputs["OPACITY"], opacity.inputs[0])
        tree.links.new(source.outputs["Opacity"], opacity.inputs[2])
        tree.links.new(opacity.outputs[0], bsdf.inputs["Alpha"])
        normal = tree.nodes.new("ShaderNodeNormalMap")
        tree.links.new(source.outputs["NORMAL"], normal.inputs["Strength"])
        tree.links.new(source.outputs["Normal"], normal.inputs["Color"])
        tree.links.new(normal.outputs["Normal"], bsdf.inputs["Normal"])
        tree.links.new(bsdf.outputs[0], output.inputs[0])
        return tree

    @staticmethod
    def setup_props(shader):
        shader.setup_opacity_blending(9, 1)
        for index, name in CONSTANT_MAP.items():
            shader.set_constant_prop(name, index)
        shader.set_color_prop("diffuse", 0)
        shader.set_texture_prop("diffuseTex2D", 0)
        shader.set_float_prop("opacity", 1)
        shader.set_texture_prop("opacityTex2D", 1)
        shader.set_float_prop("metalness", 2)
        shader.set_float_prop("roughness", 3)
        shader.set_texture_prop("normalTex2D", 4)
        shader.set_color_prop("emission", 5)
        shader.set_texture_prop("emissionTex2D", 5)
        shader.set_float_prop("emissionStrength", 6)

    @staticmethod
    def import_shader(shader):
        ClashMini.setup_props(shader)
        # The generic importer only preserves names other than "uber".
        # This preset defaults to uber_pbr, so preserve uber explicitly too.
        shader.shader["$shader"] = shader.sc_material.shader_name or "uber"
        # Normal maps contain vectors, rather than display colors.
        socket = shader.shader.inputs[4]
        if socket.is_linked:
            image = socket.links[0].from_node.image
            if image is not None:
                image.colorspace_settings.name = "Non-Color"

    @staticmethod
    def export_shader(shader):
        shader.sc_material.shader_name = "uber_pbr"
        ClashMini.setup_props(shader)
