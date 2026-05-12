import music_list


for note in music_list.twinkle_twinkle:
    cmd = "movetcp 0.1, 0.05, " + note.strip()
    if cmd:
        # IsIdle == True -> IDLE인 상태 
        # IsIdle == False -> RUN인 상태
        print(f"=========== 명령 실행: {cmd}\n")
        # ManualScript(cmd)
        # time.sleep(0.1)
        
        # while not IsIdle():
        #     pass 
            # QApplication.processEvents()
            # time.sleep(0.1)