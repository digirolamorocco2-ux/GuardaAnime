/* Only presentation and keyboard navigation. No session, media or credential changes. */
(()=>{'use strict';
const start=()=>{
 const main=document.querySelector('main'),skip=document.querySelector('.play83Skip');
 if(!main||!skip)return;
 skip.addEventListener('click',()=>{main.focus({preventScroll:true});main.scrollIntoView({block:'start',behavior:'instant'})});
 const h=document.querySelector('body>header');
 const measure=()=>{let px=0;if(h&&['sticky','fixed'].includes(getComputedStyle(h).position))px=Math.ceil(h.getBoundingClientRect().height);document.documentElement.style.setProperty('--play83-head',Math.min(px,innerHeight/2)+'px')};
 if(h&&'ResizeObserver' in window)new ResizeObserver(measure).observe(h);
 addEventListener('resize',measure,{passive:true});measure();
};
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start,{once:true});else start();
})();
