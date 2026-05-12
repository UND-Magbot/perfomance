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

class MyApp(QWidget):
    def __init__(self):
        super().__init__()
        self.initUI()

    def initUI(self):
        grid = QGridLayout()
        self.setLayout(grid)
        global spd, setspd_sld
        global ip_get, ip

        #####
        global btn
        btn = QPushButton('Connect', self)
        ip = QLineEdit('10.0.2.7')
        init_btn = QPushButton('Initialized')
        ip_hgrid = QHBoxLayout()
        ip_hgrid.addWidget(ip)
        ip_hgrid.addWidget(init_btn)
        grid.addLayout(ip_hgrid, 0, 1)
        grid.addWidget(btn, 0, 0)
        btn.setToolTip('This is a <b>QPushButton</b> widget')
        btn.resize(btn.sizeHint())
        btn.setStyleSheet("background-color: red")
        btn.clicked.connect(lambda: ToCB(ip.text()))
        init_btn.clicked.connect(CobotInit)

        #####
        timer = QTimer(self)
        timer.setInterval(10)
        timer.timeout.connect(self.datareset)
        timer.start()

        #####
        status_hgrid = QHBoxLayout()
        mode_btn = QPushButton('Mode')
        global mode_lb, robot_lb
        mode_lb = QLabel('Mode : ')
        robot_lb = QLabel('Robot : ')
        grid.addWidget(mode_btn, 1, 0)
        status_hgrid.addWidget(mode_lb)
        status_hgrid.addWidget(robot_lb)
        grid.addLayout(status_hgrid, 1, 1)
        global mode
        mode = PG_MODE.SIMULATION
        mode_btn.clicked.connect(lambda: SetProgramMode(mode))

        #####
        setspd_hgrid = QHBoxLayout()
        setspd_btn = QPushButton('Speed Bar')
        setspd_sld = QSlider(Qt.Horizontal)
        setspd_sld.setTickPosition(1)
        setspd_sld.setMaximum(100)
        setspd_sld.setMinimum(0)
        spd = float(setspd_sld.value()) * 0.01
        global spd_lb
        spd_lb = QLabel(str(float(setspd_sld.value()) * 0.01))
        setspd_hgrid.addWidget(spd_lb)
        setspd_hgrid.addWidget(setspd_sld)
        grid.addLayout(setspd_hgrid, 2, 1)
        grid.addWidget(setspd_btn, 2, 0)
        setspd_btn.clicked.connect(lambda: SetBaseSpeed(float(setspd_sld.value()) * 0.01))

        #### 1번 음악 : 반짝반짝 작은별
        music_btn4 = QPushButton('test')
        grid.addWidget(music_btn4, 5, 3)
        music_btn4.clicked.connect(lambda: self.run_script_file('test'))

        #### 1번 음악 : 반짝반짝 작은별
        music_btn1 = QPushButton('twinkle_twinkle')
        grid.addWidget(music_btn1, 5, 0)
        music_btn1.clicked.connect(lambda: self.run_script_file('twinkle_twinkle'))
        
        #### 2번 음악 
        music_btn2 = QPushButton('bear_family')
        grid.addWidget(music_btn2, 5, 1)
        music_btn2.clicked.connect(lambda: self.run_script_file('bear_family'))
        
        #### 3번 음악 
        music_btn3 = QPushButton('mountain_rabbit')
        grid.addWidget(music_btn3, 5, 2)
        music_btn3.clicked.connect(lambda: self.run_script_file('mountain_rabbit'))
        

        QToolTip.setFont(QFont('SansSerif', 10))
        self.setToolTip('This is a <b>QWidget</b> widget')
        self.setWindowTitle('Rainbow Robotics')
        self.setWindowIcon(QIcon('robotics-ci-1.png'))
        self.setGeometry(300, 300, 300, 300)
        self.show()

    def datareset(self):
        global mode, mode_lb, robot_lb
        global spd_lb
        global btn

        setspd_f2 = round(float(setspd_sld.value()) * 0.01, 2)
        spd_lb.setText(str(setspd_f2))

        if IsRobotReal():
            mode_lb.setText('Mode : REAL')
            mode = PG_MODE.SIMULATION
        else:
            mode_lb.setText('Mode : SIMULATION')
            mode = PG_MODE.REAL

        if IsIdle():
            robot_lb.setText('ROBOT : IDLE')
        else:
            robot_lb.setText('ROBOT : RUN')

        if IsCommandSockConnect() and IsDataSockConnect():
            btn.setStyleSheet("background-color: green")
            btn.setText('Connect')
        else:
            btn.setStyleSheet("background-color: red")
            btn.setText('Disconnect')

    def run_script_file(self, song_name):
        print(f"=========== {song_name} 음악 실행\n")
        
        try:
            song = getattr(music_list, song_name)  # 문자열로 변수 참조
        except AttributeError:
            print(f"'{song_name}' 없음")
            return

        # cmd_piano_home = "movetcp 0.8, 0.8, " + piano["home"]
        # if cmd_piano_home:
        #     print(f"=========== go home: {cmd_piano_home}\n")
        #     ManualScript(cmd_piano_home)
        #     time.sleep(0.1)
        #     while not IsIdle():
        #         pass
        # else:
        #     print("=========== go home: None\n")
        index = 0    

        for note in song:
            for key, value in piano.items():
                if value == note:
                    note_key = key
                    break
            print(note)
            print(note_key)
            is_first = False

            if index ==0 :
                prev = note_key 
            else :
                if 'back' in prev :
                    if 'back' in note_key:
                        is_first = False
                    else :
                        is_first = True
                    prev = note_key
                else :
                    if 'back' in note_key:
                            is_first = True
                    else :
                        is_first = False
                    prev = note_key

        
            
            if is_first == True:    
                start = time.time()  
                print("회전")      
                pos = list(map(float, note.split(',')))
                    
                pos[2] += 15
                cmd_move = f"movetcp 1, 1, {','.join(map(str, pos))}"
                cmd = "movetcp 1, 1, " + note
                if cmd:
                    print(f"===========회전 명령 실행: {cmd}\n")
                    ManualScript(cmd_move)
                    time.sleep(0.1)
                        
                    while not IsIdle():
                        time.sleep(0.01)
                
                     
                cmd_move = f"movetcp 0.8, 0.3, {','.join(map(str, pos))}"
                cmd = "movetcp 0.8, 0.3, " + note
                if cmd:
                    print(f"=========== 명령 실행: {cmd}\n")
                    ManualScript(cmd_move)
                    time.sleep(0.2)
                        
                    while not IsIdle():
                        time.sleep(0.01)

                end = time.time()
                print(f"걸린 시간: {end - start:.4f}초")     

                pos[2] += 15
                cmd_move = f"movetcp 0.8, 0.3, {','.join(map(str, pos))}"
                cmd = "movetcp 0.8, 0.3, " + note
                if cmd:
                    print(f"=========== 명령 실행: {cmd}\n")
                    ManualScript(cmd_move)
                    time.sleep(0.1)
                        
                    while not IsIdle():
                        time.sleep(0.01)
            
            else : 
                pos = list(map(float, note.split(',')))
                start = time.time()  
                print("회전")      
                pos[2] += 15
                cmd_move = f"movetcp 0.8, 0.4, {','.join(map(str, pos))}"
                cmd = "movetcp 0.8, 0.4, " + note
                if cmd:
                    print(f"=========== 명령 실행: {cmd}\n")
                    ManualScript(cmd_move)
                    time.sleep(0.1)
                        
                    while not IsIdle():
                        time.sleep(0.01)
                           
                cmd_move = f"movetcp 0.8, 0.3, {','.join(map(str, pos))}"
                cmd = "movetcp 0.8, 0.3, " + note
                if cmd:
                    print(f"=========== 명령 실행: {cmd}\n")
                    ManualScript(cmd_move)
                    time.sleep(0.2)
                        
                    while not IsIdle():
                        time.sleep(0.01)

                end = time.time()
                print(f"걸린 시간: {end - start:.4f}초")  
                         
                pos[2] += 15
                cmd_move = f"movetcp 0.8, 0.3, {','.join(map(str, pos))}"
                cmd = "movetcp 0.8, 0.3, " + note
                if cmd:
                    print(f"=========== 명령 실행: {cmd}\n")
                    ManualScript(cmd_move)
                    time.sleep(0.1)
                        
                    while not IsIdle():
                        time.sleep(0.01)  
            index +=1

if __name__ == '__main__':
    app = QApplication(sys.argv)
    ex = MyApp()
    
    sys.exit(app.exec_())
