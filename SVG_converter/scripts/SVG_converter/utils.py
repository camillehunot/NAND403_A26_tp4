import os
import re
from maya import cmds


def get_svg_name(svg_path):
    # extraire et nettoyer le nom du fichier pour etre utilise dans maya
    base_name = os.path.basename(svg_path)
    name_without_ext = os.path.splitext(base_name)[0]

    clean_name = re.sub(r'[^a-zA-Z0-9_]', '_', name_without_ext)

    if clean_name and clean_name[0].isdigit():
        clean_name = f"svg_{clean_name}"

    return clean_name or "svgMesh"


def load_plugin(plugin_name="Type"):
    if not cmds.pluginInfo(plugin_name, query=True, loaded=True):
        cmds.loadPlugin(plugin_name)
