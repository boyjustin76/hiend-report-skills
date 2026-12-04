(()=>{
 const explore=document.documentElement.dataset.design==='explore';
 const home=document.querySelector('.home'),tiles=home.querySelector('.tiles');
 const label=document.createElement('div');label.className='design-label';label.innerHTML=(explore?'02 / EXPERIMENTAL NAVIGATION':'01 / NEO-BRUTALISM')+'<span>TAIWAN AD RATING · FIELD GUIDE / 2026</span>';home.prepend(label);
 const hero=document.createElement('div');hero.className='design-hero';hero.innerHTML='<div class="design-word">'+__HERO__+'</div><div class="design-note">'+__CREDITS__+'</div>';
 home.prepend(hero);label.remove(); // 01/02 표식·FIELD GUIDE 줄 삭제(이정찬 11/18)
 const heading=document.createElement('div');heading.className='section-label';heading.innerHTML='<span class="ko">'+__INDEX_KO__+'</span><span class="en">'+__INDEX_EN__+'</span>'; // 02는 START ANYWHERE 부분만 삭제(이정찬 11/18)
 home.querySelector('.ans').after(heading);heading.after(tiles);home.querySelector('.sub').remove(); // 이정찬 11/18: 요청자·날짜 줄 빼기 // 서브2 11/18: 결론(짧은 답)을 맨 앞(두괄식, 이정찬 지시) — 인덱스는 답 다음
 if(explore)tiles.insertAdjacentHTML('afterbegin','<svg class="map-lines" viewBox="0 0 1200 650" preserveAspectRatio="none" aria-hidden="true"><g fill="none" stroke="#537562" stroke-width="2" stroke-dasharray="5 8"><path d="M150 120Q300 200 470 100T980 140Q1130 230 1110 390T860 560L600 340L400 560L160 390L150 120M470 100L600 340L980 140M160 390L600 340L1110 390"/></g><g fill="#c04a25"><circle cx="270" cy="150" r="5"/><circle cx="790" cy="218" r="5"/><circle cx="700" cy="445" r="5"/></g></svg>');

 // Keep back navigation within this standalone document, even after external entry.
 const stack=[];let last=location.hash||'#/';window.addEventListener('hashchange',()=>{if(location.hash!==last){stack.push(last);last=location.hash}});
 document.getElementById('back').onclick=()=>{const target=stack.pop()||'#/';last=target;location.hash=target};
 const focusPage=()=>{const active=document.querySelector('.page.show h2');if(active){active.tabIndex=-1;active.focus({preventScroll:true})}};window.addEventListener('hashchange',focusPage);
})();
