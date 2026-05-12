const settingsBtn = document.getElementById('settings-button');
const robotpowerbtn = document.getElementById('robotpowerbtn');
const robothomebtn = document.getElementById('robothomebtn');
const modal = document.getElementById('settings-modal');
const closeBtn = document.getElementById('close-settings');
const volumeSlider = document.getElementById('volume-slider');
const volumePopup = document.getElementById('volume-popup');

// 전체 오디오/비디오 요소 (페이지 로딩 시 수집)
const mediaElements = document.querySelectorAll('audio, video');
const extraSounds = []; // 동적 Audio() 객체는 여기에 등록

window.addEventListener('DOMContentLoaded', () => {
    const savedVolume = localStorage.getItem('appVolume');
  
    if (savedVolume !== null) {
      const value = parseFloat(savedVolume);
  
      // 슬라이더 위치 반영
      volumeSlider.value = value;
  
      // 전체 볼륨 적용
      mediaElements.forEach(el => el.volume = value);
      extraSounds.forEach(el => {
        if (el) el.volume = value;
      });
    }
  });
  
// 설정창 열기
settingsBtn.addEventListener('click', () => {
  modal.style.display = 'flex';
});

// 설정창 닫기
closeBtn.addEventListener('click', () => {
  modal.style.display = 'none';
});

// 모달 외부 클릭 시 닫기
window.addEventListener('click', (e) => {
  if (e.target === modal) modal.style.display = 'none';
});

// 볼륨 수치 표시
function showPopupVolume(value) {
  volumePopup.textContent = Math.round(value * 100);
  volumePopup.style.display = 'block';
}

function hidePopupVolume() {
  volumePopup.style.display = 'none';
}

// 볼륨 슬라이더 조작
volumeSlider.addEventListener('input', function () {
    const value = parseFloat(this.value);

    // 전체 볼륨 적용
    mediaElements.forEach(el => el.volume = value);
    extraSounds.forEach(el => {
      if (el) el.volume = value;
    });
  
    // ✅ 저장
    localStorage.setItem('appVolume', value);
  
    showPopupVolume(value);
});

let isPowerOn = false;


function toggleRobotPower() {
  if(isPowerOn) {
    fetch('http://localhost:8000/power/off')
      .then(res => res.json())
      .then(data => {
        console.log(data);
        if(data.status === 'off') {
          isPowerOn = false;
          updatePowerButton(false);
        }
      })
      .catch(console.error);
  } else {
    fetch('http://localhost:8000/power/on')
      .then(res => res.json())
      .then(data => {
        console.log(data);
        if(data.status === 'on') {
          isPowerOn = true;
          updatePowerButton(true);
        }
      })
      .catch(console.error);
  }
}

function updatePowerButton(state) {
  if (state) {
    robotpowerbtn.style.border = '2px solid rgb(0, 196, 0)';
    robotpowerbtn.style.color = 'rgb(0, 196, 0)';
    robotpowerbtn.textContent = 'ON';
    
  } else {
    robotpowerbtn.style.border = '2px solid rgb(201, 64, 0)';
     robotpowerbtn.style.color = 'rgb(201, 64, 0)';
    robotpowerbtn.textContent = 'OFF';
  }
}

function toggleRobotHome() {
  fetch('http://localhost:8000/home')
      .then(res => res.json())
      .then(data => {
        console.log(data);
      })
      .catch(console.error);
}

// 설정창 종료 버튼: 확인 후 메인 프로세스에 종료 신호 전송
// (메인 프로세스는 app.quit() → will-quit 에서 Python 서버도 함께 kill)
function exitApp() {
  if (!confirm('프로그램을 종료하시겠습니까?')) return;
  try {
    const { ipcRenderer } = require('electron');
    ipcRenderer.send('app-quit');
  } catch (e) {
    console.error('종료 신호 전송 실패:', e);
    // ipc 사용 불가 시 fallback: 현재 창 닫기
    window.close();
  }
}



volumeSlider.addEventListener('mouseup', hidePopupVolume);
volumeSlider.addEventListener('touchend', hidePopupVolume);

