import sys
import time
import json
from PyQt5.QtWidgets import QApplication
from instruments import piano, drum
from cobot import *

def main():
    app = QApplication(sys.argv)

    ip = '10.0.2.7'  # 로봇 IP 주소
    print(f"[INFO] Connecting to robot at {ip} ...")
    ToCB(ip)
    json_path = r'C:\Users\ADMIN\notes.json'

    # 연결될 때까지 대기
    timeout = 10
    start_time = time.time()
    while not (IsCommandSockConnect() and IsDataSockConnect()):
        if time.time() - start_time > timeout:
            print("[ERROR] 로봇 연결 실패 - 타임아웃")
            sys.exit(1)
        QApplication.processEvents()
        time.sleep(0.1)

    print("[INFO] 로봇 연결 성공!")
    print("[INFO] Initializing robot...")
    CobotInit()
    time.sleep(1)

    print("[INFO] Setting program mode...")
    SetProgramMode(PG_MODE.REAL)
    time.sleep(1)

    speed = 0.85
    print(f"[INFO] Setting speed: {speed}")
    SetBaseSpeed(speed)
    time.sleep(1)

    cmd_piano_home = "movetcp 0.8, 0.8, " + piano["home"]
    if cmd_piano_home:
        print(f"=========== go home: {cmd_piano_home}\n")
        ManualScript(cmd_piano_home)
        time.sleep(0.1)
        while not IsIdle():
            pass
    else:
        print("=========== go home: None\n")

    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            notes = json.load(f)  # <-- JSON 배열로 로딩
    except Exception as e:
        print(f"[ERROR] 파일 열기 실패: {e}")
        return

    delay_default = 1
    CBDigitalOut(0,DOUT_SET(1))
           
    for note in notes:
        is_drum = False
        is_end = False
        print(note)
        if not note:
            continue
        if note == '도' :
            pos_str = piano['C3']
            pos = list(map(float, pos_str.split(',')))
        
        elif note == '레' :
            pos_str = piano['D3']
            pos = list(map(float, pos_str.split(',')))
        
        elif note == '미' :
            pos_str = piano['E3']
            pos = list(map(float, pos_str.split(',')))
        
        elif note == '파' :
            pos_str = piano['F3']
            pos = list(map(float, pos_str.split(',')))
        
        elif note == '솔' :
            pos_str = piano['G3']
            pos = list(map(float, pos_str.split(',')))
        
        elif note == '라' :
            pos_str = piano['A3']
            pos = list(map(float, pos_str.split(',')))
        
        elif note == '시' :
            pos_str = piano['B3']
            pos = list(map(float, pos_str.split(',')))

        elif note == '도2' :
            pos_str = piano['C4']
            pos = list(map(float, pos_str.split(',')))

        elif note == '도#' :
            pos_str = piano['C3#']
            pos = list(map(float, pos_str.split(',')))

        elif note == '레#' :
            pos_str = piano['D3#']
            pos = list(map(float, pos_str.split(',')))
        
        elif note == '파#' :
            pos_str = piano['F3#']
            pos = list(map(float, pos_str.split(',')))
        
        elif note == '솔#' :
            pos_str = piano['G3#']
            pos = list(map(float, pos_str.split(',')))
        
        elif note == '라#' :
            pos_str = piano['A3#']
            pos = list(map(float, pos_str.split(',')))

        elif note == '도#2' :
            pos_str = piano['C4#']
            pos = list(map(float, pos_str.split(',')))
        
        elif note == '스네어' :        
            is_drum = True
            pos_str = drum['1']
            pos = list(map(float, pos_str.split(',')))
        
        elif note == '림샷' :            
            is_drum = True
            pos_str = drum['2']
            pos = list(map(float, pos_str.split(',')))
        
        elif note == '탐3' :
            is_drum = True
            pos_str = drum['3']
            pos = list(map(float, pos_str.split(',')))

        elif note == '하이햇' :
            is_drum = True
            pos_str = drum['4']
            pos = list(map(float, pos_str.split(',')))
        
        elif note == '탐1' :
            is_drum = True
            pos_str = drum['5']
            pos = list(map(float, pos_str.split(',')))

        elif note == '탐2' :
            is_drum = True
            pos_str = drum['6']
            pos = list(map(float, pos_str.split(',')))

        elif note == "크러쉬":
            is_drum = True
            pos_str = drum['7']
            pos = list(map(float, pos_str.split(',')))

        elif note == '라이드' :
            is_drum = True
            pos_str = drum['8']
            pos = list(map(float, pos_str.split(',')))
        else :
            print(f"[WARNING] 알 수 없는 note: {note}")
            continue  # pos가 없으므로 다음으로 넘어감

        # 명령 실행 (위로 올리기, 내리기 등)
        

        pos[2] += 25
        cmd_move = f"movetcp 0.8, 0.4, {','.join(map(str, pos))}"
        print(f"=========== 명령 실행: {cmd_move}\n")
        ManualScript(cmd_move)
        time.sleep(0.1)
        while not IsIdle():
            pass

        pos[2] -= 25
        cmd_move = f"movetcp 0.8, 0.3, {','.join(map(str, pos))}"
        print(f"=========== 명령 실행: {cmd_move}\n")
        ManualScript(cmd_move)
        time.sleep(0.1)
        while not IsIdle():
            pass

        pos[2] += 25
        cmd_move = f"movetcp 0.8, 0.3, {','.join(map(str, pos))}"
        print(f"=========== 명령 실행: {cmd_move}\n")
        ManualScript(cmd_move)
        time.sleep(0.1)
        while not IsIdle():
            pass       

        time.sleep(delay_default)
        
        
    if(is_end) :
        CBDigitalOut(0,DOUT_SET(0))
        is_end = False

    cmd_piano_home = "movetcp 0.8, 0.8, " + piano["home"]
    if cmd_piano_home:
        print(f"=========== go home: {cmd_piano_home}\n")
        ManualScript(cmd_piano_home)
        time.sleep(0.1)
        while not IsIdle():
            pass
    else:
        print("=========== go home: None\n")
    print("[end]")

    try:
       DisConnectToCB()
    except:
        pass

    sys.stdout.flush()
    app.quit()
    del app
    sys.exit()

if __name__ == '__main__':
    main()
