document.addEventListener('DOMContentLoaded', () => {
  const btn = document.getElementById('hintBtn');
  const box = document.getElementById('hintBox');

  if (btn && box) {
    btn.addEventListener('click', () => {
      box.classList.toggle('d-none');
      if (!box.classList.contains('d-none')) {
        showToast('Pista desbloqueada. El misterio baja, la matemática sube.', 'warning');
        box.scrollIntoView({ behavior: 'smooth', block: 'center' });
      }
    });
  }

  const feedback = document.querySelector('.mission-feedback');
  if (feedback && feedback.dataset.result === 'success') {
    launchConfetti();
    showToast('¡Misión completada! Puntos agregados al perfil.', 'success');
  }

  if (feedback && feedback.dataset.result === 'danger') {
    showToast('Misión fallida. Revisa las pistas y vuelve a intentar.', 'danger');
  }
});

function launchConfetti() {
  const colors = ['#f59e0b', '#22d3ee', '#1d4ed8', '#0f172a', '#22c55e'];
  for (let i = 0; i < 55; i++) {
    const piece = document.createElement('span');
    piece.className = 'confetti-piece';
    piece.style.left = Math.random() * 100 + 'vw';
    piece.style.background = colors[Math.floor(Math.random() * colors.length)];
    piece.style.animationDelay = Math.random() * 0.8 + 's';
    piece.style.transform = `rotate(${Math.random() * 360}deg)`;
    document.body.appendChild(piece);
    setTimeout(() => piece.remove(), 2600);
  }
}
