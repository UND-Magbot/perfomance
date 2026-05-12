import time

import sys
import time
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QIcon, QFont
from PyQt5.QtWidgets import (QApplication, QWidget, QPushButton, QToolTip, QGridLayout, QLabel, QLineEdit, QSlider,
                             QVBoxLayout, QHBoxLayout)
import music_list # 음악 계이름 적혀있는 곳 
from instruments import piano, drum
from cobot import *

CBDigitalOut(0,DOUT_SET(0))
time.sleep(2)
CBDigitalOut(0,DOUT_SET(1))