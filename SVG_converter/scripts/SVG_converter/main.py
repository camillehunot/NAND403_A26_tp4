import os
import sys
import importlib

# on a obtennue le fichier courrant : __file__
absolute_file_path = os.path.abspath(__file__) #donner le path du fichier en cours
#On trouve le path du folder
absolute_folder_path = os.path.dirname(absolute_file_path)


if absolute_folder_path not in sys.path:
    sys.path.append(absolute_folder_path)

#################################################################################

import ui
import converter

importlib.reload(converter)
importlib.reload(ui)

def main(): 

 
    global svg_converter_play
    
    try: 
        svg_converter_play.close()
        svg_converter_play.deleteLater()
      
    except Exception:
        pass

    variable_converter = converter.Converter()
    
    svg_converter_play = ui.SvgConverterUI(variable_converter) 

    svg_converter_play.show()

if __name__ == "__main__": 
    main() 


