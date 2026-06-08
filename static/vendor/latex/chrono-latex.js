(function(){
  const map={"\\ln":"ln","\\log":"log","\\sin":"sin","\\cos":"cos","\\tan":"tan","\\exp":"exp","\\pi":"π","\\theta":"θ","\\lambda":"λ","\\mu":"μ","\\partial":"∂","\\cdot":"·","\\times":"×","\\neq":"≠","\\le":"≤","\\ge":"≥","\\infty":"∞","\\int":"∫","\\sqrt":"√","\\alpha":"α","\\beta":"β","\\Delta":"Δ","\\quad":"  ","\\,":" ","\\left":"","\\right":""};
  function replaceBasic(s){
    let out=s;
    out=out.replace(/\\text\{([^{}]+)\}/g,'<span class="math-text">$1</span>');
    for(let i=0;i<5;i++) out=out.replace(/\\frac\{([^{}]+)\}\{([^{}]+)\}/g,'<span class="frac"><span class="top">$1</span><span class="bottom">$2</span></span>');
    out=out.replace(/\\sqrt\{([^{}]+)\}/g,'<span class="sqrt">$1</span>');
    out=out.replace(/\^\{([^{}]+)\}/g,'<sup>$1</sup>').replace(/_\{([^{}]+)\}/g,'<sub>$1</sub>');
    out=out.replace(/\^([A-Za-z0-9+\-]+)/g,'<sup>$1</sup>').replace(/_([A-Za-z0-9+\-]+)/g,'<sub>$1</sub>');
    out=out.replace(/\\[a-zA-Z]+|\\,/g,m=>map[m]!==undefined?map[m]:m.replace('\\',''));
    return out;
  }
  function renderNode(node){
    if(!node) return;
    let html=node.innerHTML;
    html=html.replace(/\\\[([\s\S]*?)\\\]/g,(m,expr)=>'<span class="chrono-math-block">'+replaceBasic(expr.trim())+'</span>');
    html=html.replace(/\\\(([\s\S]*?)\\\)/g,(m,expr)=>'<span class="chrono-math-inline">'+replaceBasic(expr.trim())+'</span>');
    node.innerHTML=html;
  }
  document.addEventListener('DOMContentLoaded',()=>renderNode(document.body));
})();
