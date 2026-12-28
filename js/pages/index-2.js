/* Keeps the "Scroll to explore" cue on screen from the top of the page to the end of the 3D scroll-through (hero, walk-through, slab picker),
   then lets it go. When the slab picker card rises into view the cue rides just above the card instead of covering it. */
(function(){
  var el=document.getElementById('scrollpop'), vis=document.getElementById('visualizer'); if(!el||!vis) return;
  var root=document.documentElement, pk=document.querySelector('.pick'), hd=document.querySelector('header');
  var ready=false, on=false, queued=false, lifted=false, H=44, used=false, mode='', lbl=el.querySelector('span'), ico=el.querySelector('path');
  var coarse=window.matchMedia&&window.matchMedia('(pointer:coarse)').matches;
  var TXT={down:'Scroll to explore',drag:coarse?'Drag to spin · pinch to zoom':'Drag to spin around',next:'Scroll to continue'};
  var ARW={down:'M12 4v14M6 13l6 6 6-6',drag:'M4 12h16M8 8l-4 4 4 4M16 8l4 4-4 4'};
  function label(){   // the scene is hands-on from the slab picker on: say so, then point back down the page
    var m=root.classList.contains('stage-live')?(used?'next':'drag'):'down';
    if(m===mode) return; mode=m; lbl.textContent=TXT[m]; ico.setAttribute('d',m==='drag'?ARW.drag:ARW.down); el.classList.toggle('sp-h',m==='drag');
  }
  window.addEventListener('stagetouch',function(){ used=true; q(); });
  function place(){
    queued=false;
    var y=window.scrollY, ih=window.innerHeight, base=window.innerWidth<=820?76:28;
    var end=vis.offsetTop+vis.offsetHeight-ih-12;
    var want=ready && y<end; label();
    var b=base;
    if(want && pk){
      var r=pk.getBoundingClientRect();
      if(r.top<ih-base+14){ b=Math.round(ih-r.top+14); lifted=true; }   // card is in the way: sit just above it
      else lifted=false;
      var hb=hd?hd.getBoundingClientRect().bottom:64;
      if(ih-b-H<hb+6) want=false;                                        // no room above the card: stay out of the way
    }
    if(want) el.style.bottom=lifted?b+'px':'';                         // while fading out it stays where it was
    if(want!==on){ on=want; el.classList.toggle('on',on); root.classList.toggle('sp-on',on); }
  }
  function q(){ if(!queued){ queued=true; window.requestAnimationFrame(place); } }
  window.addEventListener('scroll',q,{passive:true});
  window.addEventListener('resize',q);
  setTimeout(function(){ ready=true; var r=el.getBoundingClientRect(); if(r.height) H=r.height; place(); },1000);
})();
