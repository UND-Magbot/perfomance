from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn
import time
import threading
import json
import os
import sys
import logging
from logging.handlers import RotatingFileHandler

from python.music.cobot import *
from python.music.music_list import *
from python.music.instruments import *

# =====================[ 로그 자동 저장 ]=====================
# ~/performance_logs/robot_server.log 에 자동 저장됨.
# print() / 예외 stack trace / uvicorn 액세스 로그 모두 캡처됨.
# 5MB 단위로 회전, 최근 10개 파일 보관.
LOG_DIR = os.path.join(os.path.expanduser('~'), 'performance_logs')
os.makedirs(LOG_DIR, exist_ok=True)
LOG_PATH = os.path.join(LOG_DIR, 'robot_server.log')

_log_formatter = logging.Formatter('%(asctime)s [%(levelname)s] %(message)s')
_file_handler = RotatingFileHandler(
    LOG_PATH, maxBytes=5_000_000, backupCount=10, encoding='utf-8'
)
_file_handler.setFormatter(_log_formatter)

logger = logging.getLogger('robot_server')
logger.setLevel(logging.DEBUG)
logger.addHandler(_file_handler)


class _Tee:
    """stdout/stderr 출력을 콘솔과 로그 파일에 동시에 기록함."""
    def __init__(self, stream, level):
        self._stream = stream
        self._level = level
        self._buf = ''
        self._lock = threading.Lock()

    def write(self, data):
        with self._lock:
            try:
                self._stream.write(data)
            except Exception:
                pass
            self._buf += data
            while '\n' in self._buf:
                line, self._buf = self._buf.split('\n', 1)
                if line:
                    logger.log(self._level, line)

    def flush(self):
        with self._lock:
            try:
                self._stream.flush()
            except Exception:
                pass
            if self._buf:
                logger.log(self._level, self._buf)
                self._buf = ''


sys.stdout = _Tee(sys.stdout, logging.INFO)
sys.stderr = _Tee(sys.stderr, logging.ERROR)

# uvicorn / fastapi 내부 로그도 동일 파일에 누적
for _name in ('uvicorn', 'uvicorn.error', 'uvicorn.access', 'fastapi'):
    _l = logging.getLogger(_name)
    _l.addHandler(_file_handler)
    _l.setLevel(logging.INFO)

print(f"[INFO] log file: {LOG_PATH}")
# ============================================================

# =====================[ 타이밍/모션 파라미터 - 필요 시 숫자만 조정 ]=====================
MOVE_ACCEPT_S = 0.05
IDLE_MARGIN_S = 0.05
PUSH_MIN_S    = 0.02
BETWEEN_MIN_S = 0.00

Z_LIFT        = 13.0   # 건반 위로 들어올릴 높이
SAFE_MIN_Z    = 5.0    # 안전 최소 Z(mm) - 작업면/건반 높이에 맞게 조정
SPEED         = 1   # movetcp 첫 번째 파라미터(컨트롤러 정의에 맞게 조정)
ACC           = 1   # movetcp 두 번째 파라미터(컨트롤러 정의에 맞게 조정)
# =======================================================================================

app = FastAPI()

ROBOT_IP = "10.0.2.7"
is_connected = False
lock = threading.Lock()

# 🎵 기본 곡 정보
SONG_MAP = {
    "music1": ("music1", music1, music1_delay, music1_push),
    "babyshark": ("music2", babyshark, babyshark_delay, babyshark_push),
    "crocodile" : ("music3",crocodile, crocodile_delay, crocodile_push),
    "frog" : ("music4",frog, frog_delay, frog_push),
    "bear" : ("music5",bear, bear_delay, bear_push),
    "spider" : ("music6",spider, spider_delay, spider_push),
    "tomato" : ("music7",tomato, tomato_delay, tomato_push),
    "fine" : ("music8",fine, fine_delay, fine_push),
    "sunset" : ("music9",sunset, sunset_delay, sunset_push),
    "square" : ("music10",square, square_delay, square_push),
    "set" : ("music0",musicset,musicset_delay,musicset_push),
    "HBD" : ("music11",HBD,HBD_delay,HBD_push),
    "fish" : ("music12",fish, fish_delay, fish_push),
    "head" : ("music13",head, head_delay, head_push),
    "littlestar" : ("music14",littlestar, littlestar_delay, littlestar_push),
    "daddy" : ("music15",daddy, daddy_delay, daddy_push),
    "jingle" : ("music16",jingle, jingle_delay, jingle_push),
    "deernose" : ("music17",deernose, deernose_delay, deernose_push),

    # 필요에 따라 곡 추가
}

def _safe_sleep(sec: float):
    """음수/너무 작은 값 방지용 대기 래퍼."""
    time.sleep(max(0.0, float(sec)))

def _wait_idle(timeout_s: float = 5.0):
    """
    컨트롤러가 완전히 유휴 상태가 될 때까지 대기함.
    timeout_s 초과 또는 soft estop 감지 시 False 반환하고 빠져나옴(영구 무한대기 방지).
    """
    t0 = time.perf_counter()
    while not IsIdle():
        if time.perf_counter() - t0 > timeout_s:
            print(f"[WARN] wait_idle timeout({timeout_s}s) "
                  f"robot_state={systemstat_global.robot_state} "
                  f"estop={systemstat_global.op_stat_soft_estop_occur}")
            return False
        if IsPause():
            print("[WARN] soft estop detected during wait_idle")
            return False
        time.sleep(0.01)
    return True

def _wait_with_margins():
    """
    모션 완료 동기화 표준 절차:
    1) 큐잉/수락 안정화(MOVE_ACCEPT_S)
    2) 실제 모션 완료까지 대기(wait_idle)
    3) 잔여 진동/블렌딩 잔상 제거(IDLE_MARGIN_S)
    """
    _safe_sleep(MOVE_ACCEPT_S)
    _wait_idle()
    _safe_sleep(IDLE_MARGIN_S)

def _clamp(val, lo, hi):
    """값을 [lo, hi] 범위로 클램프."""
    return max(lo, min(hi, val))

class _Tempo:
    """
    모노토닉(perf_counter) 기준 '절대 목표 시각'까지 보정 대기하는 유틸임.
    - 누적 sleep 오차(드리프트) 최소화함.
    - granularity를 작게 하면 마지막 수 ms를 세밀하게 보정함.
    """
    def __init__(self):
        self._t_target = time.perf_counter()

    def wait(self, dt_s: float, granularity: float = 0.005):
        self._t_target += max(0.0, float(dt_s))
        while True:
            remain = self._t_target - time.perf_counter()
            if remain <= 0:
                break
            time.sleep(min(remain, granularity))

def warmup_robot():
    """출발 전 상단/하단 왕복으로 구동부 예열함."""
    print("[INFO] robot warmup")
    try:
        home_pos = list(map(float, piano["home"].split(',')))
        up = home_pos[:]
        up[2] += 20
        ManualScript(f"movetcp {SPEED}, {ACC}, {','.join(map(str, up))}")
        _wait_with_margins()

        down = home_pos[:]
        down[2] -= 0  # 필요 시 보정
        ManualScript(f"movetcp {SPEED}, {ACC}, {','.join(map(str, down))}")
        _wait_with_margins()
    except Exception as e:
        print(f"[WARN] 웜업 실패: {e}")

def play_notes(song, delay_time, push_time):
    print(f"[INFO] music start {song}")

    # if not (len(song) == len(delay_time) == len(push_time)):
    #     raise ValueError("song, delay_time, push_time 길이가 일치하지 않음")
    # if song == 'babyshark' :
    #     time.sleep(2)
    try:
        warmup_robot()

        CBDigitalOut(0, DOUT_SET(0)); _safe_sleep(0.10)
        CBDigitalOut(1, DOUT_SET(1)); _safe_sleep(0.10)
        CBDigitalOut(1, DOUT_SET(0)); _safe_sleep(0.10)
        CBDigitalOut(0, DOUT_SET(1)); _safe_sleep(0.10)

        for i, note in enumerate(song):
            pos = list(map(float, note.split(',')))
            pos[2] += 13
            ManualScript(f"movetcp 1.00, 1.00, {','.join(map(str, pos))}")
            time.sleep(0.05)
            _wait_idle()

            pos[2] -= 13
            ManualScript(f"movetcp 1.00, 1.00, {','.join(map(str, pos))}")
            time.sleep(push_time[i])
            time.sleep(0.05)
            _wait_idle()

            pos[2] += 13
            ManualScript(f"movetcp 1.00, 1.00, {','.join(map(str, pos))}")
            time.sleep(0.05)
            _wait_idle()

            time.sleep(delay_time[i])

    except Exception as e:
        print(f"[ERROR] play_notes 중 예외 발생: {e}")
    finally:
        # 어떤 상황(예외/타임아웃/estop)에서도 홈 복귀와 IO 정리는 반드시 수행
        try:
            home = piano["home"]
            if isinstance(home, str):
                home = list(map(float, home.split(',')))
            ManualScript(f"movetcp {SPEED}, {ACC}, {','.join(map(str, home))}")
            _wait_with_margins()

            CBDigitalOut(0, DOUT_SET(0)); _safe_sleep(0.10)
            CBDigitalOut(1, DOUT_SET(1)); _safe_sleep(0.10)
        except Exception as cleanup_err:
            print(f"[ERROR] cleanup 실패: {cleanup_err}")

    time.sleep(3)

    print("[INFO] music end")
    return {"status": "success"}

def _play_simple_sequence(song):
    """
    /sample 엔드포인트에서 쓰는 단순 상하 이동 데모 시퀀스 공통화임.
    """
    tempo = _Tempo()

    CBDigitalOut(0, DOUT_SET(0)); _safe_sleep(0.10)
    CBDigitalOut(1, DOUT_SET(1)); _safe_sleep(0.10)
    CBDigitalOut(1, DOUT_SET(0)); _safe_sleep(0.10)
    CBDigitalOut(0, DOUT_SET(1)); _safe_sleep(0.10)

    for note in song:
        base = list(map(float, note.split(',')))
        up = base[:];   up[2]   = _clamp(base[2] + 15, SAFE_MIN_Z, 999999.0)
        down = base[:]; down[2] = _clamp(base[2],       SAFE_MIN_Z, 999999.0)

        ManualScript(f"movetcp {SPEED}, {ACC}, {','.join(map(str, up))}")
        _wait_with_margins()
        tempo.wait(0.05)

        ManualScript(f"movetcp {SPEED}, {ACC}, {','.join(map(str, down))}")
        _wait_with_margins()
        tempo.wait(0.05)

        ManualScript(f"movetcp {SPEED}, {ACC}, {','.join(map(str, up))}")
        _wait_with_margins()
        tempo.wait(0.05)

    home = piano["home"]
    if isinstance(home, str):
        home = list(map(float, home.split(',')))
    ManualScript(f"movetcp {SPEED}, {ACC}, {','.join(map(str, home))}")
    _wait_with_margins()

@app.on_event("startup")
def connect_robot():
    global is_connected
    print("[INFO] Connecting to robot...")
    ToCB(ROBOT_IP)

    timeout = 10
    start_time = time.time()
    while not (IsCommandSockConnect() and IsDataSockConnect()):
        if time.time() - start_time > timeout:
            raise RuntimeError("[ERROR] 로봇 연결 실패 - 타임아웃")
        time.sleep(0.1)

    CobotInit()
    SetProgramMode(PG_MODE.REAL)
    SetBaseSpeed(1.00
                 )
    is_connected = True
    print("[INFO] robot connect success")

@app.get("/status")
def get_status():
    return {
        "connected": is_connected,
        "command_sock": IsCommandSockConnect(),
        "data_sock": IsDataSockConnect()
    }

@app.get("/home")
def cobot_home():
    home = piano["home"]
    cmd_piano_home = f"movetcp {SPEED}, {ACC}, " + home
    print(f"=========== go home: {cmd_piano_home}")
    ManualScript(cmd_piano_home)
    _wait_with_margins()
    _play_simple_sequence(test)
    return {"status": "ok", "cmd": cmd_piano_home}

@app.get("/play/{song_name}")
def play_song(song_name: str):
    if song_name not in SONG_MAP:
        raise HTTPException(status_code=404, detail="곡 정보 없음")

    with lock:
        _, song, delay, push = SONG_MAP[song_name]
        try:
            result = play_notes(song, delay, push)
            return {"status": "success", "song": song_name, **result}
        except Exception as e:
            return {"status": "error", "message": str(e)}

@app.get("/power/on")
def power_on():
    CobotInit()
    SetProgramMode(PG_MODE.REAL)
    SetBaseSpeed(0.5)   # 필요시 가속/속도 안전값으로 시작
    time.sleep(2)
    return {"status": "on"}

@app.get("/power/off")
def power_off():
    RobotPowerDown()
    time.sleep(1)
    return {"status": "off"}

@app.get("/sample")
def sample():
    print("[INFO] sample squance start")
    warmup_robot()
    song = test
    with lock:
        _play_simple_sequence(song)
    print("[INFO]  sample squance end")
    return {"status": "success"}

@app.get("/auto")
def auto_play():
    # 클라이언트(keboard.js)는 os.homedir()/notes.json 에 저장하므로 동일 경로에서 읽음
    json_path = os.path.join(os.path.expanduser('~'), 'notes.json')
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
    
    home = piano["home"]
    if isinstance(home, str):
        home = list(map(float, home.split(',')))
    ManualScript(f"movetcp {SPEED}, {ACC}, {','.join(map(str, home))}")
    _wait_with_margins()

    CBDigitalOut(0, DOUT_SET(0)); _safe_sleep(0.10)
    CBDigitalOut(1, DOUT_SET(1)); _safe_sleep(0.10)

    time.sleep(3)

    print("[INFO] music end")
    return {"status": "success"}

    

if __name__ == "__main__":
    uvicorn.run("robot_server:app", host="0.0.0.0", port=8000)
