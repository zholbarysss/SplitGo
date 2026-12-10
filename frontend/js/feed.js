import {L} from './finance-ui.js';
export async function render(c){c.innerHTML=`<div class="card"><h3>${L('Financial news','Финансовые новости','Қаржы жаңалықтары')}</h3><p>${L('Live news provider is not connected yet.','Источник актуальных новостей пока не подключён.','Жаңалықтар дереккөзі әлі қосылмаған.')}</p></div>`;}
