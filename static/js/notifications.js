// ChronoCarbon modern notifications
function showToast(message,type="info"){
  const zone=document.getElementById('toastZone');
  if(!zone)return;
  const el=document.createElement('div');
  const icon = type==='success'?'bi-check-circle': type==='danger'?'bi-x-circle': type==='warning'?'bi-exclamation-triangle':'bi-bell';
  el.className=`toast-custom ${type}`;
  el.innerHTML=`<div class="d-flex align-items-start gap-2"><i class="bi ${icon}"></i><div><strong>${type==='success'?'Listo':type==='danger'?'Error':type==='warning'?'Atención':'ChronoCarbon'}</strong><br><span>${message}</span></div></div>`;
  zone.appendChild(el);
  setTimeout(()=>{el.style.opacity='0';el.style.transform='translateX(25px)';setTimeout(()=>el.remove(),300)},4200);
}

document.addEventListener('DOMContentLoaded',()=>{
  document.querySelectorAll('.module-card,.metric-card,.feature-deep-card,.glossary-deep-card,.book-card').forEach((el,i)=>{
    el.style.animationDelay=`${Math.min(i*0.035,.45)}s`;
  });
  document.querySelectorAll('[data-copy]').forEach(btn=>{
    btn.addEventListener('click',()=>showToast('Texto copiado para usarlo en tu informe o sustentación.','success'));
  });
  const pageTitle=document.querySelector('.learning-hero h1');
  if(pageTitle && !sessionStorage.getItem('chronoPageTip')){
    sessionStorage.setItem('chronoPageTip','1');
    setTimeout(()=>showToast('Tip: usa esta sección para explicar al docente el propósito del proyecto.','info'),700);
  }
});
