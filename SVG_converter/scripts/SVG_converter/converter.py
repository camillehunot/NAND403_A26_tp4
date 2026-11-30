from maya import cmds

class Converter:

    def __init__(self):
        super().__init__() 
        self.svg_node = None
        self.svg_transform = None

    def create_poly(self,svg_path, extrude):

        # besoin de charger le plugin qui définit les types
        if not cmds.pluginInfo("Type", query=True, loaded=True):
            cmds.loadPlugin("Type")

        with open(svg_path, "r", encoding="utf-8") as f:
            svg_content = f.read()

        
        cmds.CreatePolygonSVG()
        selection = cmds.ls(sl=True)
        if not selection:
            return
        
        self.svg_transform = selection[0]
        historique = cmds.listHistory(self.svg_transform)
        svg_nodes = cmds.ls(historique, type="svgToPoly") or cmds.ls(historique, type="svg")
        #selon le svg il va pas etre lu de la meme facon par maya

        if svg_nodes:
            self.svg_node = svg_nodes[0] 
          
            cmds.setAttr(f"{self.svg_node}.svgPaste", svg_content, type="string")
            cmds.setAttr(f"{self.svg_node}.mode", 1) # le mode 1 = extrude
            cmds.setAttr(f"{self.svg_node}.extrudeDistance", extrude)


        self.retopo(self.svg_node, 1500)

            

    def apply_bevels(self):
        pass

    def apply_extrude(self):
        pass

    def retopo(self, my_svg_node, max_poly):
        if my_svg_node and cmds.objExists(my_svg_node):
            cmds.setAttr(f"{my_svg_node}.deformableMesh", 1)
            cmds.setAttr(f"{my_svg_node}.maxEdgeLength", 0.4)

        if not self.svg_transform or not cmds.objExists(self.svg_transform):
            return
        
        # Apply retopology
        retopo_node = cmds.polyRetopo(
            self.svg_transform,
            targetFaceCount=max_poly,
            topologyCheck=True,
            replaceOriginal=True,
            preserveHardEdges=True
        )
        return retopo_node
# -segments(-sg) , -offset(-o)

#import maya.cmds as cmds

#cmds.polyRetopo