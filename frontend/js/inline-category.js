import {API} from './api.js';
import {L,e,toast,icons} from './finance-ui.js';
import {paletteIcons} from './category-labels.js';
export function categoryCreator(host,type,onCreated){
 host.innerHTML=`<button type="button" class="btn btn-secondary" data-new>+ ${L('Create category','Создать категорию','Санат құру')}</button><div data-panel hidden style="margin-top:10px;gap:8px"><input data-name maxlength="100" placeholder="${L('Category name','Название категории','Санат атауы')}"><input type="hidden" data-icon value="tag"><div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(42px,1fr));gap:8px">${paletteIcons.map(i=>`<button type="button" class="btn btn-secondary" data-glyph="${e(i)}" aria-label="${e(i)}" style="padding:10px;border-radius:50%"><i data-lucide="${e(i)}"></i></button>`).join('')}</div><input data-color type="color" value="#6333f5"><button type="button" class="btn btn-primary" data-save>${L('Save category','Сохранить категорию','Санатты сақтау')}</button><button type="button" class="btn btn-secondary" data-cancel>${L('Cancel','Отмена','Бас тарту')}</button></div>`;
 const panel=host.querySelector('[data-panel]'), name=host.querySelector('[data-name]'), save=host.querySelector('[data-save]');
 host.querySelector('[data-new]').onclick=()=>{panel.hidden=false;panel.style.display="grid";name.focus();icons()};
 host.querySelector('[data-cancel]').onclick=()=>{panel.hidden=true;panel.style.display="none"};
 host.querySelectorAll('[data-glyph]').forEach(b=>b.onclick=()=>{host.querySelector('[data-icon]').value=b.dataset.glyph;host.querySelectorAll('[data-glyph]').forEach(x=>x.style.outline=x===b?'2px solid var(--primary)':'')});
 name.onkeydown=ev=>{if(ev.key==='Enter'){ev.preventDefault();save.click()}};
 save.onclick=async()=>{if(save.disabled)return;const value=name.value.trim();if(!value){toast(L('Enter a name','Введите название','Атау енгізіңіз'),'error');return}save.disabled=true;try{const created=await API.post('/categories/',{name:value,type,icon:host.querySelector('[data-icon]').value,color:host.querySelector('[data-color]').value});await onCreated(created);panel.hidden=true;panel.style.display="none";name.value='';}catch(err){toast(err.message,'error')}finally{save.disabled=false}};
}
