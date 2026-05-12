const { app, BrowserWindow, ipcMain, dialog } = require('electron');
const path = require('path');
const fs = require('fs');
const { spawn } = require('child_process');

let pythonServer = null;

// 렌더러(설정창 종료 버튼)에서 보낸 종료 신호 처리
ipcMain.on('app-quit', () => {
  console.log('[INFO] app-quit signal received');
  app.quit();
});

// Python 서버 기동: 환경에 따라 'python' / 'py' / 'python3' 후보를 순차 시도함.
// spawn 자체는 동기지만 ENOENT 같은 에러는 비동기 'error' 이벤트로 도착하므로,
// 반드시 once('error') 로 잡아 앱이 죽지 않도록 함.
function startPythonServer() {
  const scriptPath = path.join(__dirname, 'robot_server.py');

  if (!fs.existsSync(scriptPath)) {
    console.error(`[ERROR] robot_server.py를 찾을 수 없음: ${scriptPath}`);
    dialog.showErrorBox(
      'robot_server.py 없음',
      `다음 경로에 robot_server.py가 없습니다:\n${scriptPath}`
    );
    return;
  }

  const candidates = ['python', 'py', 'python3'];

  function tryNext(i) {
    if (i >= candidates.length) {
      console.error('[ERROR] Python 실행 파일을 찾지 못함');
      dialog.showErrorBox(
        'Python 미설치 또는 PATH 누락',
        'Python을 찾지 못했습니다.\n\n' +
        'Python 3.x를 설치하고 PATH 환경변수에 등록한 뒤 다시 실행해주세요.\n' +
        'https://www.python.org/downloads/'
      );
      return;
    }

    const cmd = candidates[i];
    let proc;
    try {
      proc = spawn(cmd, [scriptPath], { cwd: __dirname });
    } catch (e) {
      console.warn(`[WARN] spawn('${cmd}') 동기 예외: ${e.message}. 다음 후보 시도`);
      tryNext(i + 1);
      return;
    }

    let started = false;

    proc.once('spawn', () => {
      started = true;
      pythonServer = proc;
      console.log(`[INFO] Python 서버 시작: ${cmd}`);
    });

    proc.once('error', (err) => {
      if (started) {
        console.error(`[ERROR] Python 서버 런타임 오류: ${err.message}`);
        return;
      }
      console.warn(`[WARN] '${cmd}' 실행 실패(${err.code || err.message}). 다음 후보 시도`);
      tryNext(i + 1);
    });

    proc.stdout.on('data', (data) => {
      console.log(`[PYTHON SERVER]: ${data}`);
    });

    proc.stderr.on('data', (data) => {
      console.error(`[PYTHON SERVER ERROR]: ${data}`);
    });

    proc.on('close', (code) => {
      console.log(`Python server exited with code ${code}`);
    });
  }

  tryNext(0);
}

function createWindow () {
  const win = new BrowserWindow({
    width: 1920,
    height: 1080,
    fullscreen: true,
    webPreferences: {
      nodeIntegration: true,
      contextIsolation: false,
    }
  });

  win.loadFile('html/index.html');
}

app.whenReady().then(() => {
  startPythonServer();
  createWindow();
});

// 앱 종료시 python 서버도 같이 종료
app.on('will-quit', () => {
  if (pythonServer) {
    try {
      pythonServer.kill();
    } catch (e) {
      console.error('[ERROR] python server kill 실패:', e.message);
    }
  }
});
