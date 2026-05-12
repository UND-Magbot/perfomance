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
    song_name = 'babyshark'

    # 연결될 때까지 대기
    timeout = 1  # 최대 대기 시간 (초)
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

    speed = 0.5  # 85% 속도    
    print(f"[INFO] Setting speed: {speed}")
    SetBaseSpeed(speed)    
    warmup_robot()
    time.sleep(0.5)
    # 속도 설정
    speed = 0.99  # 85% 속도    
    print(f"[INFO] Setting speed: {speed}")
    SetBaseSpeed(speed)    
    time.sleep(0.5)
    

    print(f"=========== {song_name} 음악 실행\n")
        
    try:
        song = getattr(music_list, song_name)  # 문자열로 변수 참조
        delay_time = getattr(music_list, 'babyshark_delay')
        push_time = getattr(music_list, 'babyshark_push')
    except AttributeError:
        print(f"'{song_name}' 없음")
        return
    CBDigitalOut(0,DOUT_SET(0))
    time.sleep(1)
    CBDigitalOut(1,DOUT_SET(1))  
    time.sleep(1)
    CBDigitalOut(1,DOUT_SET(0))
    time.sleep(1)
    CBDigitalOut(0,DOUT_SET(1))

    time.sleep(10.5)

    index =0
    for note in song:
        print(note)
        pos = list(map(float, note.split(',')))
            
        pos[2] += 13
        cmd_move = f"movetcp 0.99, 0.99, {','.join(map(str, pos))}"
        cmd = "movetcp 0.99, 0.99, " + note
        if cmd:
            print(f"=========== 명령 실행: {cmd}\n")
            ManualScript(cmd_move)
            time.sleep(0.05)
                
            while not IsIdle():
                time.sleep(0.005)
                    
        pos[2] -= 13
        cmd_move = f"movetcp 0.99, 0.99, {','.join(map(str, pos))}"
        cmd = "movetcp 0.99, 0.99, " + note
        if cmd:
            print(f"=========== 명령 실행: {cmd}\n")
            ManualScript(cmd_move)
            time.sleep(push_time[index])
                
            while not IsIdle():
                time.sleep(0.005)
                
        pos[2] += 13
        cmd_move = f"movetcp 0.99, 0.99, {','.join(map(str, pos))}"
        cmd = "movetcp 0.99, 0.99, " + note
        if cmd:
            print(f"=========== 명령 실행: {cmd}\n")
            ManualScript(cmd_move)
            time.sleep(0.05)
    
            while not IsIdle():
                time.sleep(0.005)

        time.sleep(delay_time[index])
        index +=1

    cmd_piano_home = "movetcp 1, 1, " + piano["home"]
    if cmd_piano_home:
        print(f"=========== go home: {cmd_piano_home}\n")
        ManualScript(cmd_piano_home)
        time.sleep(0.1)
        while not IsIdle():
            pass
    else:
        print("=========== go home: None\n")
    print("[end]")
    CBDigitalOut(0,DOUT_SET(0))
    time.sleep(1)
    CBDigitalOut(1,DOUT_SET(1))  
    try:
       DisConnectToCB()
    except:
        pass  # 오류 무시해도 무방
    
    sys.stdout.flush()
    app.quit()
    del app
    sys.exit()

def warmup_robot():
    print("[INFO] 로봇 웜업 시작")
    try:
        home_pos = list(map(float, piano["home"].split(',')))
        home_pos[2] += 20  # 살짝 위로 이동
        cmd = f"movetcp 0.5, 0.5, {','.join(map(str, home_pos))}"
        ManualScript(cmd)
        while not IsIdle():
            time.sleep(0.01)
        time.sleep(1)

        home_pos[2] -= 20  # 원위치
        cmd = f"movetcp 0.5, 0.5, {','.join(map(str, home_pos))}"
        ManualScript(cmd)
        while not IsIdle():
            time.sleep(0.01)
        time.sleep(1)

        print("[INFO] 웜업 완료\n")
    except Exception as e:
        print(f"[WARN] 웜업 실패: {e}")

if __name__ == '__main__':
    main()

