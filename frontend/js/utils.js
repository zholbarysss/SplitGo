export const $ = selector =>
    document.querySelector(selector);

export const $$ = selector =>
    document.querySelectorAll(selector);

export function icons() {
    window.lucide?.createIcons();
}

export function escapeHTML(value) {
    return String(value ?? "").replace(
        /[&<>"']/g,
        character => ({
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#39;"
        })[character]
    );
}

export function money(value, currency = "KZT") {

    if (value === null || value === undefined) {
        return "—";
    }

    if (document.documentElement.dataset.privacy === "true") {
        return "••••••";
    }

    return new Intl.NumberFormat(({en:"en-US",ru:"ru-RU",kk:"kk-KZ"}[document.documentElement.lang] || "en-US"), {
        style: "currency",
        currency,
        currencyDisplay: "narrowSymbol",
        maximumFractionDigits: 2
    }).format(Number(value));
}

export function formatDate(value) {

    if (!value) return "—";

    const date = new Date(value);

    if (Number.isNaN(date.getTime())) return "—";

    const fmt=localStorage.getItem("splitgo_date_format")||"DD.MM.YYYY"; const y=date.getFullYear(),m=String(date.getMonth()+1).padStart(2,"0"),d=String(date.getDate()).padStart(2,"0"); return fmt==="YYYY-MM-DD"?`${y}-${m}-${d}`:fmt==="MM/DD/YYYY"?`${m}/${d}/${y}`:`${d}.${m}.${y}`;
}

export function toast(message, type = "success") {

    const element = document.createElement("div");

    element.className = `toast ${type}`;
    element.textContent = message;

    $("#toast-container").appendChild(element);

    setTimeout(() => element.remove(), 4000);
}

export function openModal(title, content) {

    $("#modal-title").textContent = title;
    $("#modal-content").innerHTML = content;

    const modal = $("#modal");

    if (!modal.open) {
        modal.showModal();
    }

    icons();
}

export function closeModal() {
    $("#modal").close();
}

export function emptyState(message) {
    return `
        <div class="empty-state">
            <i data-lucide="inbox"></i>
            <p>${escapeHTML(message)}</p>
        </div>
    `;
}

export function loading() {
    return `<div class="loading">Loading...</div>`;
}