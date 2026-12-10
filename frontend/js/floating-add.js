// Preserve original create handlers; only change their presentation.
export function installFloatingAdd(root, page) {
  const update = () => {
    const hub = root.querySelector('#hub-content');
    if (!hub) return;
    for(const host of hub.querySelectorAll('article .fin-toolbar, article .finance-actions, .fin-table td:last-child, article .budget-actions, article .fin-actions, article .savings-actions')) {
      if(host.querySelector('.sg-more')) continue;
      const buttons=[...host.children].filter(x=>x.tagName==='BUTTON');
      if(!buttons.length) continue;
      const menu=document.createElement('details');menu.className='sg-more';
      const summary=document.createElement('summary');summary.textContent='⋮';summary.setAttribute('aria-label','Actions / Действия / Әрекеттер');
      const panel=document.createElement('div');panel.className='sg-more-panel';
      for(const b of buttons){panel.append(b);b.addEventListener('click',()=>menu.open=false);}
      menu.append(summary,panel);host.append(menu);
    }
    if (hub.querySelector('.sg-fab-wrap')) return;
    const buttons = [...hub.querySelectorAll('.page-heading button, button[data-biz]')]
      .filter(b => /^\s*\+/.test(b.textContent) && !b.closest('details'));
    if (!buttons.length) return;
    const wrap = document.createElement('div');
    wrap.className = 'sg-fab-wrap';
    const label = ({kk:'Қосу',ru:'Добавить',en:'Add'})[document.documentElement.lang] || 'Add';
    if (buttons.length === 1) {
      const b = buttons[0];
      b.setAttribute('aria-label', b.textContent.trim());
      b.title = b.textContent.trim();
      b.classList.add('sg-fab');
      b.textContent = '+';
      wrap.append(b);
    } else {
      const menu = document.createElement('div');
      menu.className = 'sg-fab-menu card';
      menu.hidden = true;
      const trigger = document.createElement('button');
      trigger.type = 'button'; trigger.className = 'btn sg-fab';
      trigger.textContent = '+'; trigger.title = label;
      trigger.setAttribute('aria-label',label); trigger.setAttribute('aria-expanded','false');
      const toggle = open => {menu.hidden = !open; trigger.setAttribute('aria-expanded',String(open));};
      trigger.onclick = () => toggle(menu.hidden);
      for (const b of buttons) {menu.append(b); b.addEventListener('click',()=>toggle(false));}
      wrap.append(menu,trigger);
    }
    hub.append(wrap);
  };
  const observer = new MutationObserver(update);
  observer.observe(root,{childList:true,subtree:true});
  update();
  return () => observer.disconnect();
}
