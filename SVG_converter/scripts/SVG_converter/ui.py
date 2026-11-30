import os
import sys
from maya import cmds
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QDialog,
                                QWidget, QSpinBox, QDoubleSpinBox,QFileDialog, QVBoxLayout, 
                                QPushButton, QMessageBox, QGroupBox, QHBoxLayout, QLabel,QFormLayout, QTabWidget, QSlider,)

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

        button_convert = QPushButton("Convert")
        button_retopo = QPushButton("Retopologize")

        bevel_fraction_w, self.fraction_slider = self.create_slider(
            "Fraction", 1, 100, 10, divisor=100
        )
        
        bevel_segments_w, self.segments_slider = self.create_slider(
            "Segments", 1, 6, 2
        )








        # création des onglets avec les widgets
        self.create_tab("Import", [button_convert])
        self.create_tab("Bevel", [bevel_fraction_w, bevel_segments_w])
        self.create_tab("Retopologize", [button_retopo])

        # mettre QTabWidget au layout principal
        main_layout.addWidget(self.tabs)

    def on_change_bevel(self):
        # Note : pour lire la vraie valeur décimale de fraction, divisez par 100 :
        # fraction = self.fraction_slider.value() / 100.0
        pass

    def on_click_convert(self):
        pass

    def on_click_retopo(self):
        pass


    def select_path(self):
        pass


    def create_tab(self, titre, widgets):
        tab = QWidget()
        layout = QVBoxLayout(tab)

        for widget in widgets:
            layout.addWidget(widget)

        layout.addStretch()
        self.tabs.addTab(tab, titre)
        return tab


    def create_slider(self, name, minimum, maximum, value, divisor=1):
        container = QWidget()
        row = QHBoxLayout(container)
        row.setContentsMargins(0, 0, 0, 0)

        name_label = QLabel(name)
        slider = QSlider(Qt.Horizontal)
        slider.setRange(minimum, maximum)
        slider.setValue(value)

        value_label = QLabel(f"{value / divisor:g}")
        value_label.setMinimumWidth(30)
        slider.valueChanged.connect(
            lambda v: value_label.setText(f"{v / divisor:g}", self.on_change_bevel)
        )

        row.addWidget(name_label)
        row.addWidget(slider)
        row.addWidget(value_label)

        return container, slider