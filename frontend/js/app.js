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


const navigation = [

    {
        title: "overview",
        items: [
            ["dashboard", "layout-dashboard"]
        ]
    },

    {
        title: "personal",
        items: [
            ["accounts", "wallet"],
            ["transactions", "arrow-left-right"],
            ["expenses", "arrow-up-right"],
            ["income", "arrow-down-left"],
            ["budgets", "chart-pie"],
            ["savings", "target"],
            ["debts", "hand-coins"],
            ["investments", "trending-up"],
            ["subscriptions", "repeat"]
        ]
    },

    {
        title: "shared",
        items: [
            ["groups", "users"],
            ["travel", "plane"],
            ["settlements", "banknote"]
        ]
    },

    {
        title: "business",
        items: [
            ["businesses", "briefcase-business"]
        ]
    },

    {
        title: "tools",
        items: [
            ["currency", "coins"],
            ["ai", "sparkles"],
            ["receipts", "scan-line"],
            ["export", "download"]
        ]
    },

    {
        title: "settings",
        items: [
            ["settings", "settings"]
        ]
    }
];


const modules = {
    accounts: "./accounts.js",
    transactions: "./transactions.js?v=20261210g",
    expenses: "./transactions.js?v=20261210g",
    income: "./transactions.js?v=20261210g",
    budgets: "./budgets.js?v=20261210g",
    savings: "./savings.js",
    debts: "./debts.js",
    investments: "./investments.js",
    subscriptions: "./subscriptions.js",
    groups: "./groups.js",
    travel: "./travel.js",
    settlements: "./settlements.js",
    businesses: "./business.js",
    currency: "./currency.js",
    ai: "./ai.js",
    receipts: "./receipts.js",
    export: "./export.js",
    settings: "./settings.js"
};


export function renderNavigation() {

    $("#navigation").innerHTML =
        navigation.map(section => `

            <div class="nav-section">

                <div class="nav-heading">
                    ${t(section.title)}
                </div>

                ${section.items.map(([page, icon]) => `

                    <button
                        class="nav-item
                        ${state.currentPage === page ? "active" : ""}"
                        data-page="${page}"
                    >
                        <i data-lucide="${icon}"></i>

                        <span>${t(page)}</span>
                    </button>

                `).join("")}

            </div>

        `).join("");

    $$("[data-page]").forEach(button => {

        button.onclick = () => {

            navigate(button.dataset.page);
        };
    });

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

export async function navigate(page) {

    const version = ++navigationVersion;

    state.currentPage = page;

    $("#page-title").textContent = t(page);

    $("#sidebar").classList.remove("open");

    closeModal();

    renderNavigation();

    const content = $("#page-content");

    content.innerHTML = loading();

    try {

        if (page === "dashboard") {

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

        $("#retry-page").onclick = () => navigate(page);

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

        await navigate(state.currentPage);

    } catch (error) {

        toast(error.message, "error");
    }
};


async function init() {

    icons();

    initAuth(showApplication);

    const user = await restoreSession();

    if (user) {

        await showApplication(user);
    }
}


init();