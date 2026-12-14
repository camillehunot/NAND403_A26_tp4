from maya import cmds


#Créer les nodes directement (contourne une erreur a cause de l'Emprunt de MEL)
# moins digeste mais plus stable et rapide que  la commande MEL CreatePolygonSVG

def create_raw_svg_mesh(svg_path):
   
    svg_node = cmds.createNode("svgToPoly", name="svgToPoly#")
    svg_transform = cmds.createNode("transform", name="svgMesh#")
    mesh_shape = cmds.createNode("mesh", name=f"{svg_transform}Shape", parent=svg_transform)

    cmds.sets(mesh_shape, edit=True, forceElement="initialShadingGroup")
    cmds.connectAttr(f"{svg_node}.outputMesh", f"{mesh_shape}.inMesh", force=True)

    cmds.setAttr(f"{svg_node}.svgFilepath", svg_path, type="string")
    cmds.setAttr(f"{svg_node}.svgMode", 1)

    # extrusion temporaire lock les bords avec preserveHardEdges
    # cela va faire des faces temporaires mais on va les supprimer après

    if cmds.attributeQuery("enableExtrusion", node=svg_node, exists=True):
        cmds.setAttr(f"{svg_node}.enableExtrusion", 1)
        cmds.setAttr(f"{svg_node}.extrudeDistance", 1.0)

    cmds.select(svg_transform, replace=True)
    return svg_transform, svg_node


def retopo_2d(mesh_name, density=3):

    """Retopologise la face avant en 2D et supprime les faces latérales temporaires."""
    cmds.undoInfo(openChunk=True)
    try:
        if not mesh_name or not cmds.objExists(mesh_name):
            raise RuntimeError("Aucun mesh valide à retopologiser.")

        cmds.polyMergeVertex(mesh_name, distance=0.001, alwaysMergeTwoVertices=False)

        area = cmds.polyEvaluate(mesh_name, worldArea=True) or 10.0
        smart_target = int((area ** 0.5) * density)
        smart_target = max(30, min(smart_target, 400))


        # 2. Retopologiser uniquement la face plate en 2D
        result = cmds.polyRetopo(
            mesh_name,
            targetFaceCount=smart_target,
            replaceOriginal=True,
            preserveHardEdges=True
        )

        retopo_node = result[0]
        cmds.setAttr(f"{retopo_node}.faceUniformity", 0.2)
        cmds.setAttr(f"{retopo_node}.topologyRegularity", 0.7)
        cmds.setAttr(f"{retopo_node}.anisotropy", 0.2)

        # Supprimer l'historique pour figer la retopo
        cmds.delete(mesh_name, constructionHistory=True)

        #Garder uniquement les faces avant 
        # et supprimer les faces temporaires
        num_faces = cmds.polyEvaluate(mesh_name, face=True)
        faces_to_delete = []
        for i in range(num_faces):
            face = f"{mesh_name}.f[{i}]"
            normal_info = cmds.polyInfo(face, faceNormals=True)[0]
            normal_z = float(normal_info.split()[-1])
            if normal_z < 0.9:
                faces_to_delete.append(face)

        if faces_to_delete:
            cmds.delete(faces_to_delete)
    finally:
        cmds.undoInfo(closeChunk=True)

# --------------------------- Retopologie ---------------------------

def retopo_2d(mesh_name, density=3):
    """Retopologise la face avant en 2D et supprime les faces latérales temporaires."""
    cmds.undoInfo(openChunk=True)
    try:
        if not mesh_name or not cmds.objExists(mesh_name):
            raise RuntimeError("Aucun mesh valide à retopologiser.")

        cmds.polyMergeVertex(mesh_name, distance=0.001, alwaysMergeTwoVertices=False)

        area = cmds.polyEvaluate(mesh_name, worldArea=True) or 10.0
        smart_target = int((area ** 0.5) * density)
        smart_target = max(30, min(smart_target, 400))

        result = cmds.polyRetopo(
            mesh_name,
            targetFaceCount=smart_target,
            replaceOriginal=True,
            preserveHardEdges=True
        )

        retopo_node = result[0]
        cmds.setAttr(f"{retopo_node}.faceUniformity", 0.2)
        cmds.setAttr(f"{retopo_node}.topologyRegularity", 0.7)
        cmds.setAttr(f"{retopo_node}.anisotropy", 0.2)

        cmds.delete(mesh_name, constructionHistory=True)

        num_faces = cmds.polyEvaluate(mesh_name, face=True)
        faces_to_delete = []
        for i in range(num_faces):
            face = f"{mesh_name}.f[{i}]"
            normal_info = cmds.polyInfo(face, faceNormals=True)[0]
            normal_z = float(normal_info.split()[-1])
            if normal_z < 0.9:
                faces_to_delete.append(face)

        if faces_to_delete:
            cmds.delete(faces_to_delete)
    finally:
        cmds.undoInfo(closeChunk=True)

def disable_vertex_colors(svg_transform):
    # le bug visuel venait de couleur conservé dans les vertex, cette fonction corrige cela
    if not svg_transform or not cmds.objExists(svg_transform):
        return

    shapes = cmds.listRelatives(svg_transform, shapes=True, noIntermediate=True, fullPath=True) or []

    for shape in shapes:
        if cmds.nodeType(shape) == "mesh":
            if cmds.attributeQuery("displayColors", node=shape, exists=True):
                cmds.setAttr(shape + ".displayColors", False)        
# --------------------------- Extrusion ---------------------------

def apply_extrude(svg_transform, extrude):
    cmds.undoInfo(openChunk=True)
    try:
        if not svg_transform or not cmds.objExists(svg_transform):
            return

        historique = cmds.listHistory(svg_transform) or []
        extrude_nodes = cmds.ls(historique, type="polyExtrudeFace") or []

        if extrude_nodes:
            cmds.setAttr(f"{extrude_nodes[0]}.localTranslateZ", extrude)

    finally:
        cmds.undoInfo(closeChunk=True)


# --------------------------- Bevel ---------------------------

def apply_bevels(mesh_name, fraction, segments, create_if_missing=True):
  
    cmds.undoInfo(openChunk=True)
    try:
        if not mesh_name or not cmds.objExists(mesh_name):
            return

        # Chercher si polyBevel3 existe déjà dans l'historique du mesh
        historique = cmds.listHistory(mesh_name) or []
        bevel_nodes = cmds.ls(historique, type="polyBevel3") or []

        if bevel_nodes: # modifier si le bevels est déja la
            bevel_node = bevel_nodes[0]
            cmds.setAttr(f"{bevel_node}.fraction", fraction)
            cmds.setAttr(f"{bevel_node}.segments", segments)
        elif create_if_missing: # Créer le bevel si aucun n'existe
            cmds.polyBevel3(
                mesh_name,
                fraction=fraction,
                segments=segments,
                offsetAsFraction=True
            )
    finally:
        cmds.undoInfo(closeChunk=True)


def remove_bevels(mesh_name):

    cmds.undoInfo(openChunk=True)
    try:
        if not mesh_name or not cmds.objExists(mesh_name):
            return

        historique = cmds.listHistory(mesh_name) or []
        bevel_nodes = cmds.ls(historique, type="polyBevel3") or []

        if bevel_nodes:
            cmds.delete(bevel_nodes)
    finally:
        cmds.undoInfo(closeChunk=True)        

# --------------------------- retopo apres creation ---------------------------

def retopo(svg_transform, current_extrude, density=3.0):
    cmds.undoInfo(openChunk=True)
    try:
        if not svg_transform or not cmds.objExists(svg_transform):
            raise RuntimeError("No mesh to retopo.")

        # Sauvegarder le bevel puis le retirer temporairement
        historique = cmds.listHistory(svg_transform) or []
        bevel_nodes = cmds.ls(historique, type="polyBevel3") or []
        saved_bevel = None

        if bevel_nodes:
            saved_bevel = (cmds.getAttr(f"{bevel_nodes[0]}.fraction"), cmds.getAttr(f"{bevel_nodes[0]}.segments"))
            cmds.delete(bevel_nodes)

        # Supprimer l'extrude actuel s'il existe
        historique = cmds.listHistory(svg_transform) or []
        extrude_nodes = cmds.ls(historique, type="polyExtrudeFace") or []
        if extrude_nodes:
            cmds.delete(extrude_nodes)

        # Supprimer l'ancien polyRetopo s'il existe
        historique = cmds.listHistory(svg_transform) or []
        old_retopo = cmds.ls(historique, type="polyRetopo") or []
        if old_retopo:
            cmds.delete(old_retopo)

        # merge vertex et recalculer la surface sible
        cmds.polyMergeVertex(svg_transform, distance=0.001, alwaysMergeTwoVertices=False)
        area = cmds.polyEvaluate(svg_transform, worldArea=True) or 10.0
        target = int((area ** 0.5) * density)
        smart_target = max(40, min(target, 600))

        # faire la retopo sur le mesh 3D
        result = cmds.polyRetopo(
            svg_transform,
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
            svg_transform,
            localTranslateZ=current_extrude,
            divisions=1,
            keepFacesTogether=True,
        )

        # Nettoyer les normales et l'affichage
        cmds.polyNormal(svg_transform, normalMode=2, userNormalMode=0)
        cmds.polySoftEdge(svg_transform, angle=35)
        disable_vertex_colors(svg_transform)

        # remettre les bevels s'il y en avait avant
        if saved_bevel:
            apply_bevels(svg_transform, saved_bevel[0], saved_bevel[1], create_if_missing=True)

        return result

    finally:
        cmds.undoInfo(closeChunk=True)


def retopo_smart(svg_transform, density=3.0):
    cmds.undoInfo(openChunk=True)
    try:
        if not svg_transform or not cmds.objExists(svg_transform):
            raise RuntimeError("No mesh to retopo.")

        # Supprimer l'ancien polyRetopo s'il existe
        historique = cmds.listHistory(svg_transform) or []
        old_retopo = cmds.ls(historique, type="polyRetopo") or []
        if old_retopo:
            cmds.delete(old_retopo)

        # merge vertex et recalculer la surface sible
        cmds.polyMergeVertex(svg_transform, distance=0.001, alwaysMergeTwoVertices=False)
        area = cmds.polyEvaluate(svg_transform, worldArea=True) or 10.0
        target = int((area ** 0.5) * density)
        smart_target = max(40, min(target, 600))

        # faire la retopo sur le mesh 3D
        result = cmds.polyRetopo(
            svg_transform,
            targetFaceCount=smart_target,
            replaceOriginal=True,
            preserveHardEdges=True
        )

        retopo_node = result[0]
        cmds.setAttr(f"{retopo_node}.faceUniformity", 0.0)
        cmds.setAttr(f"{retopo_node}.topologyRegularity", 0.7)
        cmds.setAttr(f"{retopo_node}.anisotropy", 0.9)

        # Nettoyer les normales et l'affichage
        cmds.polyNormal(svg_transform, normalMode=2, userNormalMode=0)
        cmds.polySoftEdge(svg_transform, angle=35)
        disable_vertex_colors(svg_transform)

        return result

    finally:
        cmds.undoInfo(closeChunk=True)

def remove_retopo(svg_transform, current_extrude):
    cmds.undoInfo(openChunk=True)
    try:
        if not svg_transform or not cmds.objExists(svg_transform):
            return

        historique = cmds.listHistory(svg_transform) or []
        retopo_nodes = cmds.ls(historique, type="polyRetopo") or []

        # Si aucune retopo on ne fait rien
        if not retopo_nodes:
            return

        # Sauvegarder le bevel puis le retirer temporairement
        bevel_nodes = cmds.ls(historique, type="polyBevel3") or []
        saved_bevel = None
        if bevel_nodes:
            saved_bevel = (
            cmds.getAttr(f"{bevel_nodes[0]}.fraction"),
            cmds.getAttr(f"{bevel_nodes[0]}.segments")
            )
            cmds.delete(bevel_nodes)
            
            # Supprimer l'extrude actuel pour avoir face 2D de base
            historique = cmds.listHistory(svg_transform) or []
            extrude_nodes = cmds.ls(historique, type="polyExtrudeFace") or []
            if extrude_nodes:
                cmds.delete(extrude_nodes)

            #Supprimer le node polyRetopo
            historique = cmds.listHistory(svg_transform) or []
            retopo_nodes = cmds.ls(historique, type="polyRetopo") or []
            if retopo_nodes:
                cmds.delete(retopo_nodes)

            # remettre l'extrude de base
            cmds.polyExtrudeFacet(
                svg_transform,
                localTranslateZ=current_extrude,
                divisions=1,
                keepFacesTogether=True,
            )

            # Nettoyer les normales et l'affichage
            cmds.polyNormal(svg_transform, normalMode=2, userNormalMode=0)
            cmds.polySoftEdge(svg_transform, angle=35)
            disable_vertex_colors()

            #Remettre les bevels
            if saved_bevel:
                apply_bevels(
                    saved_bevel[0], saved_bevel[1], create_if_missing=True
                )

    finally:
        cmds.undoInfo(closeChunk=True)
