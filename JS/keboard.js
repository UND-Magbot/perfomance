currentNoteIndex = 0;

document.querySelectorAll('.key').forEach(key => {
    key.addEventListener('click', () => {
      if (currentNoteIndex >= 12) return;
      key.classList.add('active');
      currentNoteIndex = currentNoteIndex + 1
      const note = document.getElementById('note-display'+currentNoteIndex);
      const label = key.id;
      console.log(label);
      const audio = new Audio(`../videos/${label}.mp3`);
      audio.play();

      const imagePath = `../images/note1_black.png`;

      // 이미지 적용
      note.style.backgroundImage = `url('${imagePath}')`;
      updatePlayButton()
      // 클릭 300ms 후 효과 제거
      setTimeout(() => {
        key.classList.remove('active');
      }, 300);

      note.innerText = label;
      note.style.fontSize = '30px';
      note.classList.add('active');
    });

  });

  document.querySelectorAll('.key_b').forEach(key => {
    key.addEventListener('click', () => {
      if (currentNoteIndex >= 12) return;
      key.classList.add('active');
      currentNoteIndex = currentNoteIndex + 1
      const note = document.getElementById('note-display'+currentNoteIndex);
      const label = key.id;      
      const label2 = label.replace("#","반올림")
      console.log(label2);

      const audio = createAudioWithVolume(`../videos/${label2}.mp3`);
      audio.play();

      const imagePath = `../images/note1_black.png`;

      // 이미지 적용
      note.style.backgroundImage = `url('${imagePath}')`;
      updatePlayButton()
      // 클릭 300ms 후 효과 제거
      setTimeout(() => {
        key.classList.remove('active');
      }, 300);

      note.innerText = label;
      note.style.fontSize = '25px';
      note.classList.add('active');
    });

  });

document.querySelectorAll('.drum').forEach(drum => {
    drum.addEventListener('click', () => {
      document.querySelectorAll('.drum').forEach(d => d.classList.remove('active'));
      if (currentNoteIndex >= 12) return;
      drum.classList.add('active');
      currentNoteIndex = currentNoteIndex + 1
      const label = drum.id;
      console.log(label);
      const audio = createAudioWithVolume(`../videos/${label}.mp3`);
      audio.play();
      drum_effect(drum);
      updatePlayButton()
      setTimeout(() => drum.classList.remove('active'), 300);
    });
  });

  document.querySelectorAll('.drum2').forEach(drum => {
    drum.addEventListener('click', () => {
      document.querySelectorAll('.drum2').forEach(d => d.classList.remove('active'));
      if (currentNoteIndex >= 12) return;
      drum.classList.add('active');
      const label = drum.id;
      console.log(label);
      currentNoteIndex = currentNoteIndex + 1      
      const audio = createAudioWithVolume(`../videos/${label}.mp3`);
      audio.play();
      drum_effect(drum);
      updatePlayButton()
      setTimeout(() => drum.classList.remove('active'), 300);
    });
  });
  
  document.querySelector('.play').addEventListener('click', () => {
    // 스피너 포함 문구 표시
    document.querySelector('.top-banner').innerHTML = `
      <span id="loading-text" class="loading-spinner">
        로봇이 연주 중입니다
        <span class="spinner"></span>
      </span>`;
    saveNotesAndRunPython()
    // 모든 입력 비활성화
    document.querySelectorAll('.key, .key_b, .drum, .drum2, .play').forEach(el => {
      el.style.pointerEvents = 'none';
      el.style.opacity = '0.4';
    });
  
    // // 5초 후 복구 또는 다음 단계
    // setTimeout(() => {
    //   document.querySelectorAll('.key, .key_b, .drum, .drum2').forEach(el => {
    //     el.style.pointerEvents = 'auto';
    //     el.style.opacity = '1';
    //   });
    
    //   // 상단 텍스트 원래대로
    //   document.querySelector('.top-banner').innerText = '';
    
    //   // ✅ 팝업 알림
    //   document.getElementById('overlay').style.display = 'block';
    //   document.getElementById('popup').style.display = 'block';
    
    //   // ✅ 3초 후 메인 화면으로 자동 이동
    //   setTimeout(() => {
    //     location.href = 'index.html';
    //   }, 3000);
    // }, 5000);
  });

  function createAudioWithVolume(src) {
  const audio = new Audio(src);
  const savedVolume = parseFloat(localStorage.getItem('appVolume') || 1.0);
  audio.volume = savedVolume;
  return audio;
}

  function drum_effect(drum){
    const note = document.getElementById('note-display'+currentNoteIndex);    

    if(drum.id == 'red')
    {
      const imagePath = `../images/note_red.png`;
      note.style.backgroundImage = `url('${imagePath}')`;
      note.innerText = '크러쉬';
      note.style.fontSize = '15px';
      note.classList.add('active');
    }
    else if(drum.id == 'puple')
    {
      const imagePath = `../images/note_violet.png`;
      note.style.backgroundImage = `url('${imagePath}')`;
      note.innerText = '라이드';
      note.style.fontSize = '15px';
      note.classList.add('active');
    }
    else if(drum.id == 'orange')
    {
      const imagePath = `../images/note_orange.png`;
      note.style.backgroundImage = `url('${imagePath}')`;
      note.innerText = '하이햇';
      note.style.fontSize = '15px';
      note.classList.add('active');
    }
    else if(drum.id == 'yellow')
      {
        const imagePath = `../images/note_yellow.png`;
        note.style.backgroundImage = `url('${imagePath}')`;
        note.innerText = '탐1';
        note.style.fontSize = '20px';
        note.classList.add('active');
      }
    
    else if(drum.id == 'indigo')
    {
      const imagePath = `../images/note_indigo.png`;
      note.style.backgroundImage = `url('${imagePath}')`;
      note.innerText = '스네어';
      note.style.fontSize = '15px';
      note.classList.add('active');
    }
    else if(drum.id == 'green')
    {
        const imagePath = `../images/note_green.png`;
        note.style.backgroundImage = `url('${imagePath}')`;
        note.innerText = '림샷';
        note.style.fontSize = '20px';
        note.classList.add('active');
    }
    else if(drum.id == 'gray')
    {
          const imagePath = `../images/note_gray.png`;
          note.style.backgroundImage = `url('${imagePath}')`;
          note.innerText = '탐2';
          note.style.fontSize = '20px';
          note.classList.add('active');
    }
    else
    {
      const imagePath = `../images/note_blue.png`;
      note.style.backgroundImage = `url('${imagePath}')`;
      note.innerText = '탐3';
      note.style.fontSize = '20px';
      note.classList.add('active');
    }   
  }
  const maxNotes = 12;

  // 노트 취소 클릭 핸들러는 페이지 로드 시 단 한 번만 등록함
  // (이전엔 키 클릭마다 호출되어 동일 핸들러가 누적·중복 실행되는 버그 있었음)
  function setupNoteCancelHandlers() {
    for (let i = 1; i <= 12; i++) {
      const note = document.getElementById(`note-display${i}`);
      if (!note) continue;
      note.addEventListener('click', () => {
        if (i === currentNoteIndex) {
          note.style.backgroundImage = '';
          note.innerText = '';
          currentNoteIndex--;
          updatePlayButton();
        }
      });
    }
  }

  function updatePlayButton() {
    const playButton = document.getElementById('play-button');
    if (!playButton) return;
    if (currentNoteIndex == 0) {
      playButton.style.display = 'none';
    } else {
      playButton.style.display = 'block';
    }
  }

  setupNoteCancelHandlers();
  updatePlayButton();

const os = require('os');
const path = require('path');
const fs = require('fs');
const { runPython } = require('../JS/music_move2.js');

function saveNotesAndRunPython() {
  const notes = [];
  for (let i = 1; i <= currentNoteIndex; i++) {
    const note = document.getElementById(`note-display${i}`);
    notes.push(note.innerText);
  }

  const jsonData = JSON.stringify(notes, null, 2);
  const savePath = path.join(os.homedir(), 'notes.json');

  fs.writeFile(savePath, jsonData, 'utf8', (err) => {
    if (err) {
      console.error('파일 저장 실패:', err);
      return;
    }

    console.log(`노트가 성공적으로 저장되었습니다: ${savePath}`);
    runPython();
    // 저장 성공 후 Python 스크립트 실행
  });

    
}





  
