// Opcional: las páginas se leen sin JavaScript. Esto activa tamaño de texto, lectura en voz alta e impresión.
(function(){
  var pasos=[100,125,150,175,200], t=100;
  try{t=Number(localStorage.getItem('tamanoTexto'))||100}catch(e){}
  function aplicar(){
    document.documentElement.style.fontSize=t+'%';
    document.querySelectorAll('[data-valor]').forEach(function(n){n.textContent=t+' %'});
    document.querySelectorAll('[data-texto]').forEach(function(b){b.disabled=(b.dataset.texto==='-1'&&t===100)||(b.dataset.texto==='1'&&t===200)});
    try{localStorage.setItem('tamanoTexto',t)}catch(e){}
  }
  var voz=window.speechSynthesis;
  function etiqueta(b,hablando){if(b)b.querySelector('span').textContent=hablando?'Pausar':'Escuchar'}
  function leer(b){
    voz.cancel();
    var partes=[].map.call(document.querySelectorAll('[data-leer]'),function(n){return n.innerText}).join('. ');
    var u=new SpeechSynthesisUtterance(partes); u.lang='es-CO'; u.rate=0.9;
    u.onend=u.onerror=function(){etiqueta(b,false)};
    voz.speak(u); etiqueta(b,true);
  }
  document.addEventListener('click',function(e){
    var b=e.target.closest('button'); if(!b)return;
    if(b.dataset.texto){t=pasos[Math.max(0,Math.min(4,pasos.indexOf(t)+Number(b.dataset.texto)))];aplicar()}
    if(b.hasAttribute('data-imprimir'))window.print();
    if(b.dataset.audio){
      if(!voz){b.parentNode.insertAdjacentHTML('afterend','<p role="alert">Este navegador no puede leer en voz alta.</p>');return}
      var p=document.querySelector('[data-audio="escuchar"]');
      if(b.dataset.audio==='repetir')leer(p);
      else if(voz.speaking&&!voz.paused){voz.pause();etiqueta(p,false)}
      else if(voz.paused){voz.resume();etiqueta(p,true)}
      else leer(p);
    }
  });
  window.addEventListener('pagehide',function(){if(voz)voz.cancel()});
  if(document.querySelector('[data-texto]'))aplicar();
})();
