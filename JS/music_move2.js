function runPython() {
  fetch(`http://localhost:8000/auto`)
      .then(res => res.json())
      .then(data => {
        if(data.status === "success") {   
          // ✅ 팝업 알림
          document.getElementById('overlay').style.display = 'block';
          document.getElementById('popup').style.display = 'block';
        
          // ✅ 3초 후 메인 화면으로 자동 이동
          setTimeout(() => {
            location.href = 'select.html';
          }, 3000);
        } else {
          alert(`재생 실패: ${data.message}`);
        }
      })
      .catch(err => console.error(err));
  }

module.exports = { runPython };