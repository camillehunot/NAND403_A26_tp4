import os
import sys
from maya import cmds
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QDialog,
                                QWidget, QVBoxLayout, 
                                QPushButton, QMessageBox, QHBoxLayout, QLabel, QTabWidget, QSlider,)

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

        main_layout = QVBoxLayout(self)
        self.tabs = QTabWidget()


    #////////////// Création des boutons ////////////// 

        button_convert = QPushButton("Convert")
        button_retopo = QPushButton("Retopologize")

    #////////////// Création des sliders ////////////// 

        extrude_w, self.extrude_slider = self.create_slider("Extrude", 1, 100, 10, 
                                                            connect=self.on_change_extrude)
        bevel_fraction_w, self.fraction_slider = self.create_slider("Fraction", 1, 100, 10, 
                                                                    divisor=100, connect=self.on_change_bevel)   
        bevel_segments_w, self.segments_slider = self.create_slider("Segments", 1, 6, 2, 
                                                                    connect=self.on_change_bevel)


    #////////////// création des onglets avec les widgets intégrés//////////////
        self.create_tab("Import", [extrude_w, button_convert])
        self.create_tab("Bevel", [bevel_fraction_w, bevel_segments_w])
        self.create_tab("Retopologize", [button_retopo])

    #////////////// mettre QTabWidget au layout principal //////////////
        main_layout.addWidget(self.tabs)


# ////////////// Fonctions importation du svg /////////////

def select_path(self):
    pass


# ////////////// Fonctions Connect ////////////// 

    def on_change_bevel(self):
        # Note : pour lire la vraie valeur décimale de fraction, divisez par 100 :
        # fraction = self.fraction_slider.value() / 100.0
        pass

    def on_change_extrude(self):
        pass

    def on_click_convert(self):
        pass

    def on_click_retopo(self):
        pass


# //////////////  Fonctions de creation de morceaux UI ////////////// 

    def create_tab(self, titre, widgets):
        tab = QWidget()
        layout = QVBoxLayout(tab)

        for widget in widgets:
            layout.addWidget(widget)

        layout.addStretch()
        self.tabs.addTab(tab, titre)
        return tab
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
            if connect:
                connect(real_value)

        slider.valueChanged.connect(on_value_changed)

        row.addWidget(name_label)
        row.addWidget(slider)
        row.addWidget(value_label)

        return container, slider