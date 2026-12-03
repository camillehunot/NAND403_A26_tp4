from maya import cmds

class Converter:

    def __init__(self):
        super().__init__() 
        self.svg_node = None
        self.svg_transform = None


    def load_plugin(self): #le plugin qui permet d'utiliser les types   
        if not cmds.pluginInfo("Type", query=True, loaded=True):
                    cmds.loadPlugin("Type")



    def read_svg(self,svg_path):
         with open(svg_path, "r", encoding="utf-8") as f:
                     svg_content = f.read()
              



    def create_poly(self,svg_content, extrude):

        #créer le polygon à partir du svg
        cmds.CreatePolygonSVG()


        selection = cmds.ls(sl=True)

        if not selection:
            raise RuntimeError("maya didnt create mesh svg.")
        
        self.svg_transform = selection[0]


        historique = cmds.listHistory(self.svg_transform) or []


        svg_nodes = cmds.ls(historique, type="svgToPoly") or cmds.ls(historique, type="svg") or []
        #selon le svg il va pas etre lu de la meme facon par maya

        if not self.svg_node:
             raise RuntimeError("Impossible to find SVG node.")



        self.svg_node = svg_nodes[0] 
          
        cmds.setAttr(self.svg_node + ".svgPaste",svg_content,type="string")

        cmds.setAttr(self.svg_node + ".mode", 1) # le mode 1 = extrude

        cmds.setAttr(self.svg_node + ".extrudeDistance", extrude)

        
    def retopo(self, max_poly=1500):

        if not self.svg_transform or not cmds.objExists(self.svg_transform):
            raise RuntimeError("No mesh to retopo.")

        if self.my_svg_node and cmds.objExists(self.my_svg_node):
             cmds.setAttr(self.svg_node + ".deformableMesh", 1)
             cmds.setAttr(self.svg_node + ".maxEdgeLength", 0.4)

        result = cmds.polyRetopo(
                    self.svg_transform,
                    targetFaceCount=max_poly,
                    topologyCheck=True,
                    replaceOriginal=True,
                    preserveHardEdges=True
                )
        return result 




    def apply_bevels(self):
        pass

    def apply_extrude(self):
        pass

  
# -segments(-sg) , -offset(-o)

#import maya.cmds as cmds

#cmds.polyRetopo