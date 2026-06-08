function showToast(message,type="info"){const zone=document.getElementById('toastZone');if(!zone)return;const el=document.createElement('div');el.className='toast-custom';el.innerHTML=`<i class="bi bi-bell me-2"></i>${message}`;zone.appendChild(el);setTimeout(()=>{el.style.opacity='0';el.style.transform='translateX(25px)';setTimeout(()=>el.remove(),300)},3500)}document.addEventListener('DOMContentLoaded',()=>{document.querySelectorAll('.module-card,.metric-card').forEach((el,i)=>{el.style.animation=`slideUp .4s ease ${i*0.05}s both`;});});
// Utilidades nuevas ChronoCarbon
function copyTextFrom(targetId){
  const el = document.getElementById(targetId);
  if(!el) return;
  const text = el.innerText || el.textContent || '';
  navigator.clipboard.writeText(text.trim()).then(()=>showToast('Contenido copiado al portapapeles.', 'success')).catch(()=>showToast('No se pudo copiar automáticamente.', 'warning'));
}
function copyNearest(button, selector){
  const box = button.closest(selector || '.copy-box');
  if(!box) return;
  const text = box.innerText || box.textContent || '';
  navigator.clipboard.writeText(text.trim()).then(()=>showToast('Contenido copiado.', 'success'));
}
function exportTxt(filename, contentId){
  const el = document.getElementById(contentId);
  if(!el) return;
  const blob = new Blob([el.innerText || el.textContent || ''], {type:'text/plain;charset=utf-8'});
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = filename || 'chronocarbon_resultado.txt';
  a.click();
  URL.revokeObjectURL(a.href);
}
function showInputTip(input){
  const value = input.value || '';
  let msg = '';
  if(/[0-9][a-zA-Z]/.test(value) || /[a-zA-Z][a-zA-Z]/.test(value)) msg = 'Tip SymPy: usa * para multiplicar. Ejemplo: 2*x*y, no 2xy.';
  if(value.includes('^')) msg = 'Tip SymPy: usa ** para potencias. Ejemplo: x**2, no x^2.';
  const tip = input.parentElement.querySelector('.smart-input-tip');
  if(tip){ tip.textContent = msg; tip.style.display = msg ? 'block' : 'none'; }
}
document.addEventListener('DOMContentLoaded',()=>{
  document.querySelectorAll('input[name="M"], input[name="N"], input[name="expresion"], input[name="ecuacion"]').forEach(inp=>{
    if(!inp.parentElement.querySelector('.smart-input-tip')){
      const tip=document.createElement('small'); tip.className='smart-input-tip text-warning fw-semibold mt-1'; tip.style.display='none'; inp.insertAdjacentElement('afterend', tip);
    }
    inp.addEventListener('input',()=>showInputTip(inp));
  });
  try{
    if(!localStorage.getItem('chronoTourDone')){
      const modalEl = document.getElementById('tourModal');
      if(modalEl && window.bootstrap){ new bootstrap.Modal(modalEl).show(); }
      localStorage.setItem('chronoTourDone','1');
    }
    const dont = document.getElementById('tourDontShow');
    if(dont) dont.addEventListener('click',()=>localStorage.setItem('chronoTourDone','1'));
  }catch(e){}
});
