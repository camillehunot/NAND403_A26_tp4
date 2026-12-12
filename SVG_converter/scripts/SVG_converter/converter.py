import os
import re
from maya import cmds

class Converter:

    def __init__(self):
        super().__init__() 
        self.svg_node = None
        self.svg_transform = None
        self.current_extrude = 10 

    def get_svg_name(self, svg_path):
        # Extraire le nom du fichier SVG sans l'extension
        base_name = os.path.basename(svg_path)
        name_without_ext = os.path.splitext(base_name)[0]

        # Nettoyer le nom pour qu'il soit compatible avec Maya
        clean_name = re.sub(r'[^a-zA-Z0-9_]', '_', name_without_ext)

        if clean_name and clean_name[0].isdigit():
            clean_name = f"svg_{clean_name}" 

        return clean_name or "svgMesh"

    def load_plugin(self): #le plugin qui permet d'utiliser les types   
        if not cmds.pluginInfo("Type", query=True, loaded=True):
                    cmds.loadPlugin("Type")

    def create_svg_mesh(self, svg_path):
        #Créer les nodes directement (contourne une erreur a cause de l'Emprunt de MEL)
        # moins digeste mais plus stable et rapide que  la commande MEL CreatePolygonSVG

        self.svg_node = cmds.createNode("svgToPoly", name="svgToPoly#")
        self.svg_transform = cmds.createNode("transform", name="svgMesh#")
        mesh_shape = cmds.createNode("mesh", name=f"{self.svg_transform}Shape", parent=self.svg_transform)
        cmds.sets(mesh_shape, edit=True, forceElement="initialShadingGroup")
        cmds.connectAttr(f"{self.svg_node}.outputMesh", f"{mesh_shape}.inMesh", force=True)



        # extrusion temporaire lock les bords avec preserveHardEdges
        # cela va faire des faces temporaires mais on va les supprimer après
        cmds.setAttr(f"{self.svg_node}.svgFilepath", svg_path, type="string")
        cmds.setAttr(f"{self.svg_node}.svgMode", 1)



        if cmds.attributeQuery("enableExtrusion", node=self.svg_node, exists=True):
            cmds.setAttr(f"{self.svg_node}.enableExtrusion", 1)
            cmds.setAttr(f"{self.svg_node}.extrudeDistance", 1.0)

        cmds.select(self.svg_transform, replace=True)
    
    def retopo_2d(self, density=3):

        cmds.undoInfo(openChunk=True)
        try :

            if not self.svg_transform or not cmds.objExists(self.svg_transform):
                raise RuntimeError("No mesh to retopo.")


            cmds.polyMergeVertex(self.svg_transform, distance=0.001, alwaysMergeTwoVertices=False)

            area = cmds.polyEvaluate(self.svg_transform, worldArea=True) or 10.0
            smart_target = int((area ** 0.5) * density)
            smart_target = max(30, min(smart_target, 400))

            # 2. Retopologiser uniquement la face plate en 2D
            result = cmds.polyRetopo(self.svg_transform,targetFaceCount=smart_target,
                replaceOriginal=True,preserveHardEdges=True)

            retopo_node = result[0]
            cmds.setAttr(retopo_node + ".faceUniformity", 0.2)
            cmds.setAttr(retopo_node + ".topologyRegularity", 0.7)
            cmds.setAttr(retopo_node + ".anisotropy", 0.2)

            # Supprimer l'historique pour figer la retopo
            cmds.delete(self.svg_transform, constructionHistory=True)

            #Garder uniquement les faces avant 
            # et supprimer les faces temporaires
            num_faces = cmds.polyEvaluate(self.svg_transform, face=True)
            faces_to_delete = []
            for i in range(num_faces):
                face = f"{self.svg_transform}.f[{i}]"
                normal_info = cmds.polyInfo(face, faceNormals=True)[0]
                normal_z = float(normal_info.split()[-1])
                if normal_z < 0.9:
                    faces_to_delete.append(face)

            if faces_to_delete:
                cmds.delete(faces_to_delete)

        finally:
            cmds.undoInfo(closeChunk=True)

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

    def create_poly(self, svg_path,extrude, use_svg_name=False):
        cmds.undoInfo(openChunk=True)
        try : 

            self.current_extrude = extrude

            self.load_plugin()

            self.create_svg_mesh(svg_path)

            self.retopo_2d()
                
            cmds.polyExtrudeFacet(self.svg_transform,
                localTranslateZ=extrude,
                divisions=1,
                keepFacesTogether=True)
                
            # assure que les normales sont correctes pour l'affichage
            cmds.polyNormal(self.svg_transform, normalMode=2, userNormalMode=0)
            cmds.polySoftEdge(self.svg_transform, angle=35)
                
            self.disable_vertex_colors()

            # Renommer le mesh à la toute fin si la case est true 
            if use_svg_name and self.svg_transform and cmds.objExists(self.svg_transform):
                new_name = self.get_svg_name(svg_path)

                # cmds.rename retourne le nom final 
                self.svg_transform = cmds.rename(self.svg_transform, new_name)

            return self.svg_transform

        finally:
            cmds.undoInfo(closeChunk=True)

   
    # --------------------------- Bevel --------------------------- 


    def apply_bevels(self, fraction, segments,create_if_missing=True):
        cmds.undoInfo(openChunk=True)
        try : 
            if not self.svg_transform or not cmds.objExists(self.svg_transform):
                return

            # Chercher si polyBevel3 existe déjà dans l'historique du mesh
            historique = cmds.listHistory(self.svg_transform) or []
            bevel_nodes = cmds.ls(historique, type="polyBevel3") or []

            if bevel_nodes: # modifier si le bevels est déja la
                
                bevel_node = bevel_nodes[0]
                cmds.setAttr(f"{bevel_node}.fraction", fraction)
                cmds.setAttr(f"{bevel_node}.segments", segments)
            elif create_if_missing:

                # 1. Sélectionner toutes les arêtes du mesh
                cmds.select(f"{self.svg_transform}.e[*]", replace=True)

                # 2. Filtrer uniquement les arêtes ayant un angle entre 45° et 180° (les contours à 90°)
                cmds.polySelectConstraint(
                    mode=2,
                    type=0x8000,  # 0x8000 correspond aux arêtes (edges)
                    angle=True,
                    anglebound=(45, 180),
                )
                hard_edges = cmds.ls(selection=True, flatten=True)

                # 3. Réinitialiser la contrainte pour ne pas bloquer la sélection future dans Maya
                cmds.polySelectConstraint(disable=True)

                # 4. Appliquer le bevel uniquement sur ces arêtes
                if hard_edges:
                    cmds.polyBevel3(
                        hard_edges,
                        fraction=fraction,
                        segments=segments,
                        offsetAsFraction=True,
                    )

                # Resélectionner l'objet proprement
                cmds.select(self.svg_transform, replace=True)

        finally:
            cmds.undoInfo(closeChunk=True)

    def remove_bevels(self):
        cmds.undoInfo(openChunk=True)
        try:
            if not self.svg_transform or not cmds.objExists(self.svg_transform):
                return

            historique = cmds.listHistory(self.svg_transform) or []
            bevel_nodes = cmds.ls(historique, type="polyBevel3") or []

            if bevel_nodes:
                cmds.delete(bevel_nodes)

        finally:
            cmds.undoInfo(closeChunk=True)
   
    # --------------------------- Extrusion --------------------------- 
  

    def apply_extrude(self, extrude):
        cmds.undoInfo(openChunk=True)
        try:
            self.current_extrude = extrude
            if not self.svg_transform or not cmds.objExists(self.svg_transform):
                return

            historique = cmds.listHistory(self.svg_transform) or []
            extrude_nodes = cmds.ls(historique, type="polyExtrudeFace") or []

            if extrude_nodes:
                cmds.setAttr(f"{extrude_nodes[0]}.localTranslateZ", extrude)

        finally:
            cmds.undoInfo(closeChunk=True)

    # ---------------------------  retopo apres creation --------------------------- 
            
    def retopo(self, density=3.0):
        cmds.undoInfo(openChunk=True)
        try :
            if not self.svg_transform or not cmds.objExists(self.svg_transform):
                raise RuntimeError("No mesh to retopo.")

            #Sauvegarder le bevel puis le retirer temporairement
            historique = cmds.listHistory(self.svg_transform) or []
            bevel_nodes = cmds.ls(historique, type="polyBevel3") or []
            saved_bevel = None

            if bevel_nodes:
                saved_bevel = (cmds.getAttr(f"{bevel_nodes[0]}.fraction"),cmds.getAttr(f"{bevel_nodes[0]}.segments"))
                cmds.delete(bevel_nodes)

            # Supprimer l'extrude actuel s'il existe
            historique = cmds.listHistory(self.svg_transform) or []
            extrude_nodes = cmds.ls(historique, type="polyExtrudeFace") or []
            if extrude_nodes:
                cmds.delete(extrude_nodes)

            # Supprimer l'ancien polyRetopo s'il existe
            historique = cmds.listHistory(self.svg_transform) or []
            old_retopo = cmds.ls(historique, type="polyRetopo") or []
            if old_retopo:
                cmds.delete(old_retopo)



            # merge vertex et recalculer la surface sible
            cmds.polyMergeVertex(self.svg_transform, distance=0.001, alwaysMergeTwoVertices=False)
            area = cmds.polyEvaluate(self.svg_transform, worldArea=True) or 10.0
            target = int((area ** 0.5) * density)
            smart_target = max(40, min(target, 600))

            # faire la retopo sur le mesh 3D
            result = cmds.polyRetopo(
                self.svg_transform,
                targetFaceCount=smart_target,
                replaceOriginal=True,
                preserveHardEdges=True
            )

            retopo_node = result[0]
            cmds.setAttr(f"{retopo_node}.faceUniformity", 0.0)
            cmds.setAttr(f"{retopo_node}.topologyRegularity", 0.7)
            cmds.setAttr(f"{retopo_node}.anisotropy", 0.9)

            # remettre l'extrude 
            cmds.polyExtrudeFacet(
                self.svg_transform,
                localTranslateZ=self.current_extrude,
                divisions=1,
                keepFacesTogether=True,
            )

            # Nettoyer les normales et l'affichage
            cmds.polyNormal(self.svg_transform, normalMode=2, userNormalMode=0)
            cmds.polySoftEdge(self.svg_transform, angle=35)
            self.disable_vertex_colors()

            # remettre les bevels s'il y en avait avant
            if saved_bevel:
                self.apply_bevels(saved_bevel[0], saved_bevel[1], create_if_missing=True)

            return result

        finally:
            cmds.undoInfo(closeChunk=True)

    def retopo_smart(self, density=3.0):
        cmds.undoInfo(openChunk=True)
        try:
            if not self.svg_transform or not cmds.objExists(self.svg_transform):
                raise RuntimeError("No mesh to retopo.")

            # trouver et save le bevel si actif 
            historique = cmds.listHistory(self.svg_transform) or []
            bevel_nodes = cmds.ls(historique, type="polyBevel3") or []
            saved_bevel = None
            if bevel_nodes:
                saved_bevel = (
                    cmds.getAttr(f"{bevel_nodes[0]}.fraction"),
                    cmds.getAttr(f"{bevel_nodes[0]}.segments"),
                )
                cmds.delete(bevel_nodes)

            # Nettoyer l'historique (extrude, ancien retopo, merges) pour revenir à base retopo_2d
            for node_type in ("polyExtrudeFace", "polyRetopo", "polyMergeVert", "polyTriangulate", "polyQuad"):
                historique = cmds.listHistory(self.svg_transform) or []
                nodes = cmds.ls(historique, type=node_type) or []
                if nodes:
                    cmds.delete(nodes)

            # remettre extrude
            cmds.polyExtrudeFacet(
                self.svg_transform,
                localTranslateZ=self.current_extrude,
                divisions=1,
                keepFacesTogether=True,
            )

            # remettre le bevel s'il existait
            if saved_bevel:
                self.apply_bevels(saved_bevel[0], saved_bevel[1], create_if_missing=True)

            # merge les sommets et marquer les arêtes dures 
            cmds.polyMergeVertex(self.svg_transform, distance=0.001, alwaysMergeTwoVertices=False)
            cmds.polyNormal(self.svg_transform, normalMode=2, userNormalMode=0)
            cmds.polySoftEdge(self.svg_transform, angle=30)

            # Calculer densité cible 
            area = cmds.polyEvaluate(self.svg_transform, worldArea=True) or 10.0
            target = int((area ** 0.5) * density)
            smart_target = max(60, min(target, 1200))

            # 7. start polyRetopo en lock les aretes dures
            result = cmds.polyRetopo(
                self.svg_transform,
                targetFaceCount=smart_target,
                replaceOriginal=True,
                preserveHardEdges=True
            )

            retopo_node = result[0]
            cmds.setAttr(f"{retopo_node}.faceUniformity", 0.0)
            cmds.setAttr(f"{retopo_node}.topologyRegularity", 0.7)
            cmds.setAttr(f"{retopo_node}.anisotropy", 0.9)

            # corriger les n-gone : on triangulate et apr`s en met en quad`
            cmds.select(self.svg_transform, replace=True)
            cmds.polySelectConstraint(mode=3, type=0x0008, size=3)
            ngons = cmds.ls(selection=True, flatten=True)
            cmds.polySelectConstraint(disable=True)

            if ngons:
                cmds.polyTriangulate(ngons)
                cmds.polyQuad(self.svg_transform, angle=30, keepGroupBorder=True)

            # clean les vertex color
            cmds.polySoftEdge(self.svg_transform, angle=35)
            self.disable_vertex_colors()
            cmds.select(self.svg_transform, replace=True)

            return result

        finally:
            cmds.undoInfo(closeChunk=True)

    def remove_retopo(self):
        cmds.undoInfo(openChunk=True)
        try:
            if not self.svg_transform or not cmds.objExists(self.svg_transform):
                return

            historique = cmds.listHistory(self.svg_transform) or []
            retopo_nodes = cmds.ls(historique, type="polyRetopo") or []

            # Si aucune retopo on ne fait rien
            if not retopo_nodes:
                return

            #Sauvegarder le bevel puis le retirer temporairement
            bevel_nodes = cmds.ls(historique, type="polyBevel3") or []
            saved_bevel = None
            if bevel_nodes:
                saved_bevel = (
                    cmds.getAttr(f"{bevel_nodes[0]}.fraction"),
                    cmds.getAttr(f"{bevel_nodes[0]}.segments"),
                )
                cmds.delete(bevel_nodes)

            # Supprimer l'extrude actuel pour avoir face 2D de base
            historique = cmds.listHistory(self.svg_transform) or []
            extrude_nodes = cmds.ls(historique, type="polyExtrudeFace") or []
            if extrude_nodes:
                cmds.delete(extrude_nodes)

            #Supprimer le node polyRetopo
            historique = cmds.listHistory(self.svg_transform) or []
            retopo_nodes = cmds.ls(historique, type="polyRetopo") or []
            if retopo_nodes:
                cmds.delete(retopo_nodes)

            # remettre l'extrude de base
            cmds.polyExtrudeFacet(
                self.svg_transform,
                localTranslateZ=self.current_extrude,
                divisions=1,
                keepFacesTogether=True,
            )

            # Nettoyer les normales et l'affichage
            cmds.polyNormal(self.svg_transform, normalMode=2, userNormalMode=0)
            cmds.polySoftEdge(self.svg_transform, angle=35)
            self.disable_vertex_colors()

            #Remettre les bevels
            if saved_bevel:
                self.apply_bevels(
                    saved_bevel[0], saved_bevel[1], create_if_missing=True
                )

        finally:
            cmds.undoInfo(closeChunk=True)
