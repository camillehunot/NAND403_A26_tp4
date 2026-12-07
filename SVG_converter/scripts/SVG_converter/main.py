import importlib
from . import converter, ui

importlib.reload(converter)
importlib.reload(ui)

svg_converter_play = None

def main(): 

 
    global svg_converter_play

    if svg_converter_play is not None:
        try: 
            svg_converter_play.close()
    
        except Exception:
    
            pass

    variable_converter = converter.Converter()
    
    svg_converter_play = ui.SvgConverterUI(variable_converter) 

    svg_converter_play.show()

if __name__ == "__main__": 
    main() 



