import os
import sys
from maya import cmds
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QDialog,
                                QWidget, QSpinBox ,QFileDialog, QVBoxLayout, 
                                QPushButton, QMessageBox, QHBoxLayout, QLabel)

from maya import OpenMayaUI as omui
from shiboken6 import wrapInstance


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
        self.main_layout = QVBoxLayout(self)
        #call importer un svg
        self.button_convert = QPushButton("Convert")
        self.button_retopo = QPushButton("Retopologize")

        poly_layout, self.max_poly_spin = self.create_spin_box("Max Polygons" , 10, 4000, 2000)




        self.main_layout.addLayout(poly_layout)

        self.button_convert.clicked.connect(self.on_click_convert)
        self.main_layout.addWidget(self.button_convert)

        self.button_retopo.clicked.connect(self.on_click_convert_retopo)
        self.main_layout.addWidget(self.button_retopo)

    def on_click_convert(self):
        pass

    def on_click_convert_retopo(self):
        pass


    def select_path(self):
        pass


    def create_spin_box(self, label_text, min_value, max_value, default_value):
        layout = QHBoxLayout()
        label = QLabel(label_text)
        spin_box = QSpinBox()
        spin_box.setRange(min_value, max_value)
        spin_box.setValue(default_value)

        layout.addWidget(label)
        layout.addWidget(spin_box)
        
        return layout, spin_box 