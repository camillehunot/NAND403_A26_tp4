from maya import cmds
from maya import mel


def create_shelf():
    shelf_name = "SVG Converter"
    top_shelf = mel.eval("$tmp = $gShelfTopLevel")

    if cmds.shelfLayout(shelf_name, exists=True):
        buttons = cmds.shelfLayout(shelf_name, query=True, childArray=True) or []
        for button in buttons:
            cmds.deleteUI(button)
    else:
        cmds.shelfLayout(shelf_name, parent=top_shelf)

    cmds.shelfButton(
        parent=shelf_name,
        label="SVG_converter",
        annotation="Ouvrir SVG convertor",
        image1="svg_converter.png",
        imageOverlayLabel="SVG",
        command="import SVG_converter; SVG_converter.main()",
        sourceType="python",
    )

    cmds.saveAllShelves(top_shelf)