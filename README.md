# SVG Converter

Module Maya permettant de convertir un fichier SVG en mesh.

## Installation

1. Copie **`svgconverter.mod`** et le dossier **`SVG_converter`** dans le dossier `modules` de Maya, côte à côte : `C:\Users\<nom>\Documents\maya\modules`
>Note : Si le dossier `modules` n'existe pas, crée-le.
2. Redémarre Maya complètement (un module n'est lu qu'au démarrage).
3. Un onglet **SVG converter** apparaît dans le shelf.

## Utilisation

#### Création du mesh
1. Clique sur l'onglet **SVG_converter** du shelf, puis sur l'icons **SVG**.
2. Dans la fenêtre, clique sur copier le chemin (path) de votre SVG. Il est aussi possible de le rechercher directement sur votre ordinateur 
    avec le bouton **browse**.
3. Si vous souhaitez que le mesh créé conserve le nom du fichier, cochez la check box.
4. À l'aide du slider sélectionner la profondeur du mesh en cm.
5. Cliquer sur le bouton **convert** pour confirmer et lancer la création.

#### Modification du mesh

##### Ajouter un Bevel
1. Cliquer sur l'onglet **Bevel**
2. Sélectionner la valeur de fractions du bevel à l'aide du slider.
3. Sélectionner la quantité de segments à l'aide du bevel à l'aide du slider.

>Note : Un bouton remove bevel est présent si vous souhaitez retirer les bevels