(()=>{
 // 스크립트가 도는 환경(PC 브라우저)용 보강만. 화면 구성·이동·한영 전환은 스크립트 없이도 동작(CSS :target·라디오).
 const stack=[];let last=location.hash||'#/';window.addEventListener('hashchange',()=>{if(location.hash!==last){stack.push(last);last=location.hash}});
 document.getElementById('back').onclick=()=>{const target=stack.pop()||'#/';last=target;location.hash=target};
 const focusPage=()=>{const active=document.querySelector('.page.show h2');if(active){active.tabIndex=-1;active.focus({preventScroll:true})}};window.addEventListener('hashchange',focusPage);
 const sync=()=>{const en=document.getElementById('lang-en');if(en)en.checked=document.documentElement.getAttribute('data-lang')==='en'};
 ['bko','ben'].forEach(id=>document.getElementById(id).addEventListener('click',()=>setTimeout(sync,0)));sync();
})();
