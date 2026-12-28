  (function(){
    // Coming from the catalogue: go back in history so the list keeps its place.
    // Anywhere else (search result, shared link, another cabinet): plain link to the catalogue.
    try{
      var r=document.referrer?new URL(document.referrer):null;
      if(r&&r.origin===location.origin&&/\/kitchen-cabinet-styles(\.html)?$/.test(r.pathname)&&history.length>1){
        [].slice.call(document.querySelectorAll('[data-cab-back]')).forEach(function(a){
          a.addEventListener('click',function(e){e.preventDefault();history.back();});
        });
      }
    }catch(e){}
    // Floating back button: show it once the one at the top has scrolled out of view.
    try{
      var top=document.querySelector('.cab-back-row'),fl=document.querySelector('.cab-back--float');
      if(top&&fl&&'IntersectionObserver' in window){
        new IntersectionObserver(function(en){fl.classList.toggle('is-on',!en[0].isIntersecting);},{rootMargin:'-60px 0px 0px 0px'}).observe(top);
      }else if(fl){fl.classList.add('is-on');}
    }catch(e){}
  })();
