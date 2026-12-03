import os
import sys

# on a obtennue le fichier courrant : __file__
absolute_file_path = os.path.abspath(__file__) #donner le path du fichier en cours
#On trouve le path du folder
absolute_folder_path = os.path.dirname(absolute_file_path)


#ajouter le absolute_folder_path au path de python pour qu'il puisse trouver le path
sys.path.append(absolute_folder_path)

#################################################################################

import importlib
import ui
importlib.reload(ui).SvgConverterUI

import importlib
import converter

importlib.reload(converter)

def main(): #definition fonction main

    print("MAIN STARTED")
 
    global svg_converter_play #global permet que la variable svg_converter_play soit accessible partout, 
    try: 
        svg_converter_play.ui.close()
      
    except Exception:
        pass

    variable_converter = converter.Converter()
    
    svg_converter_play = ui.SvgConverterUI(variable_converter) 

    svg_converter_play.show()

if __name__ == "__main__": 
    main() 


