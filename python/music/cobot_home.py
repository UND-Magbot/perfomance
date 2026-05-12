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

def main():
    app = QApplication(sys.argv)

    ip = '10.0.2.7'  # 로봇 IP 주소
    print(f"[INFO] Connecting to robot at {ip} ...")
    ToCB(ip)

    # 연결될 때까지 대기
    timeout = 10  # 최대 대기 시간 (초)
    start_time = time.time()
    while not (IsCommandSockConnect() and IsDataSockConnect()):
        if time.time() - start_time > timeout:
            print("[ERROR] 로봇 연결 실패 - 타임아웃")
            sys.exit(1)
        QApplication.processEvents()
        time.sleep(0.1)

    print("[INFO] 로봇 연결 성공!")

    # 로봇 초기화
    print("[INFO] Initializing robot...")
    CobotInit()
    time.sleep(1)

    # 프로그램 모드 설정
    print("[INFO] Setting program mode...")
    SetProgramMode(PG_MODE.REAL)  # 실제 연결 시 PG_MODE.REAL로 변경 가능
    time.sleep(1)

    # 속도 설정
    speed = 0.7  # 85% 속도    
    print(f"[INFO] Setting speed: {speed}")
    SetBaseSpeed(speed)    
    time.sleep(15.2)


    cmd_piano_home = "movetcp 0.8, 0.8, " + piano["home"]
    if cmd_piano_home:
        print(f"=========== go home: {cmd_piano_home}\n")
        ManualScript(cmd_piano_home)
        time.sleep(0.1)
        while not IsIdle():
            time.sleep(0.01)
    else:
        print("=========== go home: None\n")
    try:
       DisConnectToCB()
    except:
        pass  # 오류 무시해도 무방
    

    print("homeOK")
    sys.stdout.flush()
    app.quit()
    del app
    sys.exit()

if __name__ == '__main__':
    main()

