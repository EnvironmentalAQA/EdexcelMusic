(function(){
var reduce=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
function has(attr,n){return attr&&(' '+attr+' ').indexOf(' '+n+' ')>=0}
function setup(fig){
  var n=+fig.getAttribute('data-steps')||1,i=1,timer=null,svg=fig.querySelector('svg');
  var caps=fig.querySelectorAll('.dk-caps li'),cnt=fig.querySelector('.dk-n'),play=fig.querySelector('.dk-play');
  fig.classList.add('js');
  if(reduce&&svg&&svg.pauseAnimations){try{svg.pauseAnimations()}catch(e){}}
  function show(k){
    i=Math.max(1,Math.min(n,k));
    fig.querySelectorAll('[data-s]').forEach(function(el){
      var s=el.getAttribute('data-s');var lo=+s.split('-')[0],hi=s.indexOf('-')>0?+s.split('-')[1]:1e9;
      el.classList.toggle('dk-hide',i<lo||i>hi)});
    fig.querySelectorAll('[data-only]').forEach(function(el){el.classList.toggle('dk-hide',!has(el.getAttribute('data-only'),i))});
    fig.querySelectorAll('[data-hl]').forEach(function(el){el.classList.toggle('dk-on',has(el.getAttribute('data-hl'),i))});
    caps.forEach(function(c,j){c.classList.toggle('on',j==i-1)});
    if(cnt)cnt.textContent='Step '+i+' of '+n;
  }
  function stop(){if(timer){clearInterval(timer);timer=null}play.innerHTML='&#9654; Play'}
  function go(){if(timer){stop();return}if(i>=n)show(1);play.innerHTML='&#10074;&#10074; Pause';
    timer=setInterval(function(){if(i>=n){stop();return}show(i+1)},3200)}
  fig.querySelector('.dk-ctl').addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;var a=b.getAttribute('data-a');
    if(a=='play')return go();stop();if(a=='next')show(i+1);else if(a=='prev')show(i-1);else if(a=='first')show(1)});
  fig.setAttribute('tabindex','0');
  fig.addEventListener('keydown',function(e){if(e.key=='ArrowRight'){stop();show(i+1)}else if(e.key=='ArrowLeft'){stop();show(i-1)}});
  show(1);
}
function init(){document.querySelectorAll('.dk-anim').forEach(setup)}
if(document.readyState=='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();
