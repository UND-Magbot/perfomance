function runPythonAndNavigate() {
    fetch(`http://localhost:8000/sample`)
    .then(res => res.json())
    .then(data => {
      if(data.status === "success") {
        // alert(`${songName} 재생 완료!`);
        window.location.href = 'select1_1.html';
      } else {
        alert(`재생 실패: ${data.message}`);
      }
    })
    .catch(err => console.error(err));
}