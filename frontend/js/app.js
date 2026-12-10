import {installFloatingAdd} from './floating-add.js';
import { API } from "./api.js";

import {
    initAuth,
    restoreSession
} from "./auth.js";

import {
    $,
    $$,
    icons,
    toast,
    loading,
    closeModal,
    escapeHTML
} from "./utils.js";

import {
    t,
    setLanguage,
    translatePage
} from "./i18n.js";

import {
    renderDashboard
} from "./dashboard.js";


export const state = {
    user: null,
    settings: null,
    currentPage: "dashboard",
    currency: "KZT"
};


const sections = [
 ['dashboard','layout-dashboard',['dashboard']],
 ['budgetHub','wallet',['expenses','income','accounts','budgets','dashboardStats','transactions','categories','savings','subscriptions']],
 ['debts','hand-coins',['debts']], ['investments','trending-up',['investments']],

 ['businesses','briefcase-business',['businesses']], ['feed','newspaper',['feed','currency']],
 ['profileHub','user',['settings','export','ai']]
];
const hubs={budgetHub:'expenses',profileHub:'settings',dashboardStats:'dashboardStats'};
const sectionFor=p=>sections.find(x=>x[2].includes(p)||x[0]===p);
function tabs(page){const section=sectionFor(page);if(!section||section[2].length<2)return '';const button=(p,label,active)=>`<button class="btn ${active?'btn-primary':'btn-secondary'}" data-tab="${p}">${label}</button>`;if(section[0]==='budgetHub'){const plan=['budgets','savings','subscriptions'],expense=['expenses','transactions','categories'];const main=[['expenses',expense],['income',['income']],['accounts',['accounts']],['budgets',plan],['dashboardStats',['dashboardStats']]];const sub=plan.includes(page)?plan:expense.includes(page)?expense:[];return `<div class="hub-tabs">${main.map(([p,children])=>button(p,t(p==='budgets'?'planHub':p),children.includes(page))).join('')}</div>${sub.length?`<div class="hub-tabs">${sub.map(p=>button(p,t(p),p===page)).join('')}</div>`:''}`;}return `<div class="hub-tabs">${section[2].map(p=>button(p,t(p),p===page)).join('')}</div>`;}
const modules = {
    feed: "./feed.js",
    accounts: "./accounts.js",
    transactions: "./transactions.js?v=20261210g",
    expenses: "./transactions.js?v=20261210g",
    income: "./transactions.js?v=20261210g",
    budgets: "./budgets.js?v=20261210g",
    savings: "./savings.js",
    categories: "./categories.js",
    debts: "./debts.js?v=accordion1",
    investments: "./investments.js?v=final3",
    subscriptions: "./subscriptions.js",
    businesses: "./business.js",
    currency: "./currency.js",
    ai: "./ai.js?v=final3",
    export: "./export.js",
    settings: "./settings.js"
};


let expanded = null;
const localized = (en,ru,kk) => ({en,ru,kk}[document.documentElement.lang] || en);
const filterMenus = {
 debts: [['all','All','Все','Барлығы'],['loan','Loans','Кредиты','Кредиттер'],['installment','Installments','Рассрочки','Бөліп төлеу'],['borrowed','My debts','Мои долги','Менің қарыздарым'],['lent','Owed to me','Мои должники','Маған қарыздар']],
 investments: [['all','All','Все','Барлығы'],['deposit','Deposits','Депозиты','Депозиттер'],['market','Stock market','Фондовый рынок','Қор нарығы']]
};
export function renderNavigation() {
 const nav = $("#navigation");
 nav.innerHTML=sections.map(([page,icon,children])=>{
 const expandable=children.length>1||!!filterMenus[page];
 const open=expanded===page;
 const active=sectionFor(state.currentPage)?.[0]===page;
 const items=filterMenus[page]?.map(([key,...names])=>[page,localized(...names),key]) || (page==='budgetHub'?['expenses','income','accounts','budgets','dashboardStats']:children).map(p=>[p,t(p==='budgets'?'planHub':p),'']);
 return `<div class="nav-group"><button class="nav-item ${active?'active':''}" data-section="${page}" ${expandable?`aria-expanded="${open}"`:''}><i data-lucide="${icon}"></i><span>${t(page)}</span>${expandable?`<i class="nav-chevron" data-lucide="${open?'chevron-down':'chevron-right'}"></i>`:''}</button>${expandable?`<div class="nav-submenu" ${open?'':'hidden'}>${items.map(([p,label,f])=>`<button class="nav-item nav-child ${state.currentPage===p&&(!f||f===(state.resourceFilter||'all'))?'active':''}" data-child="${p}" data-resource-filter="${f}">${escapeHTML(label)}</button>`).join('')}</div>`:''}</div>`;
 }).join('');
 nav.querySelectorAll('[data-section]').forEach(b=>b.onclick=()=>{const p=b.dataset.section;const section=sections.find(x=>x[0]===p);if(section[2].length>1||filterMenus[p]){expanded=expanded===p?null:p;renderNavigation();}else{expanded=null;navigate(p);}});
 nav.querySelectorAll('[data-child]').forEach(b=>b.onclick=()=>navigate(b.dataset.child,b.dataset.resourceFilter||'all'));
 icons();
}

export function applySettings(settings) {

    state.settings = settings;

    state.currency = settings.currency || "KZT";

    setLanguage(settings.language || "en");
    localStorage.setItem("splitgo_date_format",settings.date_format||"DD.MM.YYYY");

    let theme = settings.theme || "light";

    if (theme === "system") {

        theme = window.matchMedia(
            "(prefers-color-scheme: dark)"
        ).matches ? "dark" : "light";
    }

    document.documentElement.dataset.theme = theme;

    document.documentElement.dataset.privacy =
        String(settings.privacy_mode || false);

    document.documentElement.style.setProperty(
        "--primary",
        settings.accent_color || "#6333f5"
    );

    $("#quick-add span").textContent =
        t("addTransaction");

    $("#logout-button span").textContent =
        t("logout");

    renderNavigation();

    translatePage();
    $(".profile-info small").textContent=t("personalAccount");
    $("#current-date").textContent=document.documentElement.lang==="kk"?`${new Date().getDate()} ${["қаңтар","ақпан","наурыз","сәуір","мамыр","маусым","шілде","тамыз","қыркүйек","қазан","қараша","желтоқсан"][new Date().getMonth()]} ${new Date().getFullYear()}, ${["жексенбі","дүйсенбі","сейсенбі","сәрсенбі","бейсенбі","жұма","сенбі"][new Date().getDay()]}`:new Date().toLocaleDateString(document.documentElement.lang,{weekday:"long",day:"numeric",month:"long",year:"numeric"});
}


export async function loadSettings() {

    const settings = await API.get("/settings/");

    applySettings(settings);

    return settings;
}


let navigationVersion = 0;
let stopFloatingAdd = null;

export async function navigate(page, filter = "all") {

    page = hubs[page] || page;
    const version = ++navigationVersion;

    state.currentPage = page;
    state.resourceFilter = filter;
    expanded = sectionFor(page)?.[0] || null;

    $("#page-title").textContent = t(page);

    $("#sidebar").classList.remove("open");

    closeModal();

    renderNavigation();

    const root = $("#page-content");
    stopFloatingAdd?.();
    $("#quick-add").hidden = page !== "dashboard";
    $("#quick-add").classList.add("sg-fab");
    $("#quick-add").setAttribute("aria-label", t("add"));
    $("#quick-add").textContent = "+";
    root.innerHTML = (page==='budgets'||page==='savings'||page==='subscriptions'||page==='expenses'||page==='transactions'||page==='categories' ? tabs(page).replace(/<div class="hub-tabs">.*?<\/div>/,'') : '') + '<div id="hub-content"></div>';
    root.querySelectorAll('[data-tab]').forEach(b=>b.onclick=()=>navigate(b.dataset.tab));
    const content = $("#hub-content");

    content.innerHTML = loading();
    stopFloatingAdd = installFloatingAdd(root, page);

    try {

        if (page === "dashboard" || page === "dashboardStats") {

            await renderDashboard(content, state);

        } else if (modules[page]) {

            const module = await import(modules[page]);

            if (version !== navigationVersion) return;

            if (typeof module.render === "function") {

                await module.render(content, state);

            } else {

                content.innerHTML = `
                    <div class="card empty-state">

                        <i data-lucide="construction"></i>

                        <h3>${t(page)}</h3>

                        <p>Module is being prepared.</p>

                    </div>
                `;
            }
        }

        icons();

    } catch (error) {

        if (version !== navigationVersion) return;

        content.innerHTML = `

            <div class="card empty-state">

                <i data-lucide="alert-circle"></i>

                <h3>Unable to load page</h3>

                <p>${escapeHTML(error.message)}</p>

                <button
                    id="retry-page"
                    class="btn btn-primary"
                    style="margin-top:20px"
                >
                    Retry
                </button>

            </div>
        `;

        content.querySelector("#retry-page").onclick = () => navigate(page);

        icons();
    }
}


async function showApplication(user) {

    state.user = user;

    $("#username").textContent = user.username;

    $("#user-avatar").textContent =
        user.username.charAt(0).toUpperCase();

    $("#auth-screen").hidden = true;

    $("#app-screen").hidden = false;

    $("#current-date").textContent =
        new Date().toLocaleDateString(undefined, {
            weekday: "long",
            day: "numeric",
            month: "long",
            year: "numeric"
        });

    try {

        await loadSettings();

    } catch (error) {

        toast(error.message, "error");
    }

    await navigate("dashboard");
}


$("#menu-button").onclick = () => {

    $("#sidebar").classList.toggle("open");
};


$("#close-modal").onclick = closeModal;


$("#profile-button").onclick = () => {

    navigate("settings");
};


$("#notification-button")?.remove();


$("#quick-add").onclick = async () => {

    await navigate("transactions");

    const module = await import("./transactions.js?v=20261210g");

    if (typeof module.openCreateTransaction === "function") {

        await module.openCreateTransaction(state);
    }
};


$("#theme-button").onclick = async () => {

    const current =
        document.documentElement.dataset.theme;

    const theme =
        current === "dark" ? "light" : "dark";

    try {

        const settings = await API.get("/settings/");

        const updated = await API.put(
            "/settings/",
            {
                ...settings,
                theme
            }
        );

        applySettings(updated);

        await navigate(state.currentPage, state.resourceFilter);

    } catch (error) {

        toast(error.message, "error");
    }
};


async function init() {

    icons();

    initAuth(showApplication);

    try {
        const user = await restoreSession();
        if (user) await showApplication(user);
    } catch (error) {
        const box = $("#auth-error");
        box.textContent = error.message + " ";
        const retry = document.createElement("button");
        retry.type = "button";
        retry.textContent = "Retry / Повторить / Қайталау";
        retry.onclick = () => window.location.reload();
        box.append(retry);
    }
}


init();