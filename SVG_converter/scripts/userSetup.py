from maya import cmds

def _init_SVG_converter():
    from SVG_converter import shelf
    shelf.create_shelf()

if not cmds.about(batch=True):
    cmds.evalDeferred(_init_SVG_converter)