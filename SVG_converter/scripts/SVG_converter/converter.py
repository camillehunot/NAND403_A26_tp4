from maya import cmds

class Converter:

    def __init__(self):
        super().__init__() 
        self.svg_node = None
        self.svg_transform = None

    def load_plugin(self): #le plugin qui permet d'utiliser les types   
        if not cmds.pluginInfo("Type", query=True, loaded=True):
                    cmds.loadPlugin("Type")


    def create_svg_mesh(self, svg_path, extrude):

        cmds.CreatePolygonSVG()

        selection = cmds.ls(sl=True)

        if not selection:
            raise RuntimeError("Maya didn't create SVG mesh.")

        self.svg_transform = selection[0]
        historique = cmds.listHistory(self.svg_transform) or []
        svg_nodes = cmds.ls(historique, type="svgToPoly") or []



        if not svg_nodes:
            raise RuntimeError("Impossible to find SVG node.")

        self.svg_node = svg_nodes[0]

       # Importer le fichier SVG directement
        cmds.setAttr(
            self.svg_node + ".svgFilepath",
            svg_path,
            type="string"
        )

    # Configurer le mode
        cmds.setAttr(self.svg_node + ".svgMode", 1)

    # Configurer l'extrusion
        extrude_nodes = cmds.ls(historique, type="typeExtrude") or []

        if extrude_nodes:
            extrude_node = extrude_nodes[0]
            cmds.setAttr(extrude_node + ".extrudeDistance", extrude)

        
    def retopo(self, density=15.0):

        if not self.svg_transform or not cmds.objExists(self.svg_transform):
            raise RuntimeError("No mesh to retopo.")

        if self.svg_node and cmds.objExists(self.svg_node):
            cmds.setAttr(self.svg_node + ".maxEdgeLength", 0.4)


         # merge les vertex superposés 
        cmds.polyMergeVertex(self.svg_transform, 
                             distance=0.001, 
                             alwaysMergeTwoVertices=False)

        # calcul nombre de faces idéal selon surface du mesh
        area = cmds.polyEvaluate(self.svg_transform, worldArea=True) or 10.0
        smart_target = int(max(300, min(area * density, 25000)))

        #  Lancer la retopo
        result = cmds.polyRetopo(
            self.svg_transform,
            targetFaceCount=smart_target,
            replaceOriginal=True,
            preserveHardEdges=True
        )

        # Ajuster paramètres adaptatifs
        retopo_node = result[0]
        cmds.setAttr(retopo_node + ".faceUniformity", 0.2)
        cmds.setAttr(retopo_node + ".topologyRegularity", 0.7)
        cmds.setAttr(retopo_node + ".anisotropy", 0.2)


 
        return result

    def disable_vertex_colors(self):
        # le bug visuel venait de couleur conservé dans les vertex, cette fonction corrige cela

        if not self.svg_transform or not cmds.objExists(self.svg_transform):
            return

        shapes = cmds.listRelatives(self.svg_transform,shapes=True,noIntermediate=True,fullPath=True) or []

        for shape in shapes:
            if cmds.nodeType(shape) == "mesh":
                if cmds.attributeQuery("displayColors",node=shape,exists=True):
                    cmds.setAttr(shape + ".displayColors", False)


    #--------------------------- Fonction principale qui rassemble la création --------------------------- 

    def create_poly(self, svg_path, extrude,):

        self.load_plugin()

        self.create_svg_mesh(svg_path, extrude)

        self.retopo(200)

        self.disable_vertex_colors()

        return self.svg_transform

   
    # --------------------------- Bevel --------------------------- 


    def apply_bevels(self, fraction, segments):
        if not self.svg_transform or not cmds.objExists(self.svg_transform):
            return

        # Chercher si polyBevel3 existe déjà dans l'historique du mesh
        historique = cmds.listHistory(self.svg_transform) or []
        bevel_nodes = cmds.ls(historique, type="polyBevel3") or []

        if bevel_nodes: # modifier si le bevels est déja la
           
            bevel_node = bevel_nodes[0]
            cmds.setAttr(f"{bevel_node}.fraction", fraction)
            cmds.setAttr(f"{bevel_node}.segments", segments)
        else:
            # Créer le bevel si aucun n'existe
            cmds.polyBevel3(
                self.svg_transform,
                fraction=fraction,
                segments=segments,
                offsetAsFraction=True
            )


    def remove_bevels(self):
        if not self.svg_transform or not cmds.objExists(self.svg_transform):
            return

        historique = cmds.listHistory(self.svg_transform) or []
        bevel_nodes = cmds.ls(historique, type="polyBevel3") or []

        if bevel_nodes:
            cmds.delete(bevel_nodes)
   
    # --------------------------- Extrusion --------------------------- 
  

    def apply_extrude(self, extrude):
        if not self.svg_transform or not cmds.objExists(self.svg_transform):
            return

        historique = cmds.listHistory(self.svg_transform) or []
        extrude_nodes = cmds.ls(historique, type="typeExtrude") or []

        if extrude_nodes:
            cmds.setAttr(f"{extrude_nodes[0]}.extrudeDistance", extrude)


  
