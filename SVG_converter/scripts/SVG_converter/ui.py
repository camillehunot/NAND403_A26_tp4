import os
import sys
from maya import cmds
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QDialog,
                                QWidget, QVBoxLayout, 
                                QPushButton, QMessageBox, QHBoxLayout, QLineEdit, QLabel, QTabWidget, QSlider,)

from maya import OpenMayaUI as omui
from shiboken6 import wrapInstance
from PySide6.QtGui import QKeySequence, QShortcut



def maya_main_window():
    pointer = omui.MQtUtil.mainWindow()
    return wrapInstance(int(pointer), QWidget)


class SvgConverterUI(QDialog):
    def __init__(self, variable_converter): 
    
        super().__init__(maya_main_window())
        self.setWindowTitle("SVG converter Tool")  
        self.converter = variable_converter

        self.create_ui()


    def create_ui(self):

        main_layout = QVBoxLayout(self)
        self.tabs = QTabWidget()


        text_instruction = QLabel("Enter svg path")
      

        self.text = QLineEdit(self) #zone ou on va pouvoir écrire le chemin du fichier .json
   


    #////////////// Création des boutons ////////////// 

        button_convert = QPushButton("Convert")
        button_retopo = QPushButton("Retopologize")
        button_remove_bevel = QPushButton("Remove Bevel")
        button_cancel_retopo = QPushButton("Cancel Retopologize")

        button_convert.clicked.connect(self.on_click_convert)
        button_retopo.clicked.connect(self.on_click_retopo)
        button_remove_bevel.clicked.connect(self.on_click_remove_bevel)
        button_cancel_retopo.clicked.connect(self.on_click_remove_retopo)

    #////////////// Création des sliders ////////////// 

        extrude_w, self.extrude_slider = self.create_slider("Extrude", 1, 100, 10, 
                                                            connect=self.on_change_extrude)
        bevel_fraction_w, self.fraction_slider = self.create_slider("Fraction", 1, 100, 10, 
                                                                    divisor=100, connect=self.on_change_bevel)   
        bevel_segments_w, self.segments_slider = self.create_slider("Segments", 1, 6, 2, 
                                                                    connect=self.on_change_bevel)


    #////////////// création des onglets avec les widgets intégrés//////////////
        self.create_tab("Import", [text_instruction,self.text, extrude_w, button_convert])
        self.create_tab("Bevel", [bevel_fraction_w, bevel_segments_w,button_remove_bevel])
        self.create_tab("Retopologize", [button_retopo, button_cancel_retopo])


    #////////////// mettre QTabWidget au layout principal //////////////
        main_layout.addWidget(self.tabs)


    def create_slider(self, name, minimum, maximum, value, divisor=1,connect=None):
        container = QWidget()
        row = QHBoxLayout(container)
        row.setContentsMargins(0, 0, 0, 0)

        name_label = QLabel(name)
        slider = QSlider(Qt.Horizontal)
        slider.setRange(minimum, maximum)
        slider.setValue(value)

        value_label = QLabel(f"{value / divisor:g}")
        value_label.setMinimumWidth(30)


        def on_value_changed(v):
            real_value = v / divisor
            value_label.setText(f"{real_value:g}")


        def on_released():
            if connect:
                real_value = slider.value() / divisor
                connect(real_value)

        slider.valueChanged.connect(on_value_changed)
        slider.sliderReleased.connect(on_released)
        row.addWidget(name_label)
        row.addWidget(slider)
        row.addWidget(value_label)

        return container, slider


# ////////////// Fonctions importation du svg /////////////

    def select_path(self):

        svg_path = self.text.text().strip().strip('"')

        if not svg_path:
            QMessageBox.warning(self, "Warning", "No svg file path provided") 
            self.text.setStyleSheet("background-color: #FF3232; color: #155724;") 
            return False 

        if not os.path.exists(svg_path):
            QMessageBox.warning(self, "Warning", "Path not valid") 
            self.text.setStyleSheet("background-color: #FF3232; color: #155724;") 
            return False 

        self.text.setStyleSheet("")
        
        if os.path.exists(svg_path):
            self.text.setStyleSheet("background-color: #8EFFC1; color: #155724;")
            return svg_path


    def load_svg(self):

        svg_path = self.select_path()
        if not svg_path:
            return  

        base_extrude = self.extrude_slider.value()

        try:
            self.converter.create_poly(svg_path, base_extrude)

        except Exception as e:
            QMessageBox.critical(self,"Conversion error",f"Convert failed:\n{e}")
       

# ////////////// Fonctions Connect ////////////// 

    def on_change_bevel(self, value=None):
        fraction = self.fraction_slider.value() / 100.0
        segments = self.segments_slider.value()

        try:
        
            self.converter.apply_bevels(fraction, segments)

        except Exception as e:
            QMessageBox.critical(
                self,
                "Bevels error",
                f"Apply bevels failed:\n{e}"
            )

    def on_click_remove_bevel(self):
        try:
            self.converter.remove_bevels()
        except Exception as e:
            QMessageBox.critical(
                self,
                "Bevel error",
                f"Remove bevel failed:\n{e}"
            )



    def on_change_extrude(self, value=None):

        extrude_value = self.extrude_slider.value()
        try:
                
            self.converter.apply_extrude(extrude_value)
            
        except Exception as e:
            QMessageBox.critical(self,
            "Extrude error",
            f"Apply extrude failed:\n{e}")



    def on_click_convert(self):
        self.load_svg()


    def on_click_retopo(self):
        try:
            self.converter.retopo()
        except Exception as e:
            QMessageBox.critical(self,"Retopology error",f"Retopology failed:\n{e}")

    def on_click_remove_retopo(self):
        try:
            self.converter.remove_retopo()
        except Exception as e:
            QMessageBox.critical(self,"Retopology error",f"Remove retopo failed:\n{e}")

# //////////////  Fonctions de creation de morceaux UI ////////////// 

    def create_tab(self, titre, widgets):
        tab = QWidget()
        layout = QVBoxLayout(tab)

        for widget in widgets:
            layout.addWidget(widget)

        layout.addStretch()
        self.tabs.addTab(tab, titre)
        return tab


