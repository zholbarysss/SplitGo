import {L} from './finance-ui.js';
import {categoryName} from './category-labels.js';
import { API } from "./api.js";

import {
    money,
    escapeHTML,
    formatDate,
    emptyState,
    icons
} from "./utils.js";

import { t } from "./i18n.js";


let charts = [];


function destroyCharts() {

    charts.forEach(chart => chart.destroy());

    charts = [];
}


function statCard(label, value, icon, color = "") {

    return `

        <div class="card stat-card">

            <div class="stat-icon">
                <i data-lucide="${icon}"></i>
            </div>

            <div class="stat-label">
                ${label}
            </div>

            <div class="stat-value ${color}">
                ${value}
            </div>

        </div>
    `;
}


function accountCard(account) {

    const color = /^#[0-9a-f]{6}$/i.test(account.color || "")
        ? account.color
        : "#6333f5";

    return `

        <div class="bank-card"
             style="background:linear-gradient(135deg,${color},#242038)">

            <div class="bank-card-header">

                <strong>
                    ${escapeHTML(account.bank==="other"?L("Other","Другой","Басқа"):account.bank)}
                </strong>

                <i data-lucide="${account.account_type==='deposit'?'piggy-bank':'credit-card'}"></i>

            </div>

            <div>

                <p>${escapeHTML(account.name)}</p>

                <div class="bank-balance">
                    ${money(account.balance, account.currency)}
                </div>

            </div>

            <div class="bank-card-footer">

                <span>
                    ${account.last_four
                        ? "•••• " + escapeHTML(account.last_four)
                        : escapeHTML(account.account_type==="deposit"?L("Savings","Накопления","Жинақ"):account.account_type)}
                </span>

                <strong>
                    ${escapeHTML(
                        (account.card_network || account.currency)
                        .toUpperCase()
                    )}
                </strong>

            </div>

        </div>
    `;
}


function transactionsTable(transactions) {

    if (!transactions.length) {

        return emptyState(t("noData"));
    }

    return `

        <div class="table-container">

            <table>

                <thead>
                    <tr>
                        <th>${t("name")}</th>
                        <th>${t("type")}</th>
                        <th>${t("date")}</th>
                        <th>${t("amount")}</th>
                    </tr>
                </thead>

                <tbody>

                    ${transactions.map(item => `

                        <tr>

                            <td>
                                ${escapeHTML(item.title)}
                            </td>

                            <td>
                                <span class="badge">
                                    ${escapeHTML(({income:t("income"),expense:t("expenses"),transfer:L("Transfer","Перевод","Аударым")})[item.type]||item.type)}
                                </span>
                            </td>

                            <td>
                                ${formatDate(item.transaction_date)}
                            </td>

                            <td class="${
                                item.type === "income"
                                    ? "positive"
                                    : item.type === "expense"
                                        ? "negative"
                                        : ""
                            }">

                                ${money(item.amount, item.currency)}

                            </td>

                        </tr>

                    `).join("")}

                </tbody>

            </table>

        </div>
    `;
}


function getMonthlyData(transactions) {

    const months = [];

    const now = new Date();

    for (let i = 5; i >= 0; i--) {

        const date = new Date(
            now.getFullYear(),
            now.getMonth() - i,
            1
        );

        months.push({
            year: date.getFullYear(),
            month: date.getMonth(),
            label: document.documentElement.lang==="kk"?["Қаң","Ақп","Нау","Сәу","Мам","Мау","Шіл","Там","Қыр","Қаз","Қар","Жел"][date.getMonth()]:date.toLocaleDateString(document.documentElement.lang, {
                month: "short"
            }),
            income: 0,
            expense: 0
        });
    }

    transactions.forEach(item => {

        const date = new Date(item.transaction_date);

        const month = months.find(entry =>

            entry.year === date.getFullYear() &&
            entry.month === date.getMonth()
        );

        if (!month) return;

        if (item.type === "income") {

            month.income += Number(item.amount);

        } else if (item.type === "expense") {

            month.expense += Number(item.amount);
        }
    });

    return months;
}


function renderCharts(transactions, categories) {

    destroyCharts();

    if (!window.Chart) return;

    if (document.documentElement.dataset.privacy === "true") return;

    const months = getMonthlyData(transactions);

    const textColor = getComputedStyle(
        document.documentElement
    ).getPropertyValue("--muted").trim();

    const barCanvas = document.getElementById("income-chart");

    if (barCanvas) {

        charts.push(new Chart(barCanvas, {

            type: "bar",

            data: {

                labels: months.map(item => item.label),

                datasets: [
                    {
                        label: t("income"),
                        data: months.map(item => item.income),
                        backgroundColor: "#6333f5",
                        borderRadius: 7
                    },
                    {
                        label: t("expenses"),
                        data: months.map(item => item.expense),
                        backgroundColor: "#c4b5fd",
                        borderRadius: 7
                    }
                ]
            },

            options: {

                responsive: true,
                maintainAspectRatio: false,

                plugins: {
                    legend: {
                        position: "bottom",
                        labels: {
                            color: textColor
                        }
                    }
                },

                scales: {
                    x: {
                        grid: {
                            display: false
                        },
                        ticks: {
                            color: textColor
                        }
                    },
                    y: {
                        beginAtZero: true,
                        ticks: {
                            color: textColor
                        }
                    }
                }
            }
        }));
    }


    const categoryTotals = Object.create(null);

    transactions
        .filter(item => item.type === "expense")
        .forEach(item => {

            const category = categories.find(
                category => category.id === item.category_id
            );

            const name = categoryName(category);

            categoryTotals[name] =
                (categoryTotals[name] || 0)
                + Number(item.amount);
        });


    const doughnutCanvas =
        document.getElementById("spending-chart");

    if (doughnutCanvas && Object.keys(categoryTotals).length) {

        charts.push(new Chart(doughnutCanvas, {

            type: "doughnut",
            plugins:[{id:"centerTotal",afterDraw(chart){const {ctx,chartArea:a}=chart;ctx.save();ctx.fillStyle=textColor;ctx.textAlign="center";ctx.textBaseline="middle";ctx.font="bold 16px sans-serif";ctx.fillText(money(Object.values(categoryTotals).reduce((s,v)=>s+v,0),transactions[0]?.currency||"KZT"),(a.left+a.right)/2,(a.top+a.bottom)/2);ctx.restore();}}],

            data: {

                labels: Object.keys(categoryTotals),

                datasets: [
                    {
                        data: Object.values(categoryTotals),

                        backgroundColor: [
                            "#6333f5",
                            "#a78bfa",
                            "#14b8a6",
                            "#f59e0b",
                            "#ec4899",
                            "#3b82f6",
                            "#94a3b8"
                        ],

                        borderWidth: 0
                    }
                ]
            },

            options: {

                responsive: true,
                maintainAspectRatio: false,
                cutout: "72%",

                plugins: {
                    legend: {
                        position: "bottom",
                        labels: {
                            color: textColor
                        }
                    }
                }
            }
        }));

    } else if (doughnutCanvas) {

        doughnutCanvas.getContext("2d").clearRect(0,0,doughnutCanvas.width,doughnutCanvas.height);
    }
}


async function getAllTransactions() {

    const result = [];

    const limit = 500;

    let offset = 0;

    while (true) {

        const batch = await API.get(
            `/transactions/?limit=${limit}&offset=${offset}`
        );

        if (!Array.isArray(batch)) {

            throw new Error("Unexpected transactions response");
        }

        result.push(...batch);

        if (batch.length < limit) break;

        offset += limit;
    }

    return result;
}


export async function renderDashboard(container, state) {

    destroyCharts();

    const [
        accounts,
        transactions,
        categories,
        goals
    ] = await Promise.all([

        API.get("/accounts/"),

        getAllTransactions(),

        API.get("/categories/"),
        API.get("/savings/?include_archived=true")
    ]);

    if (!["dashboard","dashboardStats"].includes(state.currentPage)) return;

    const currency = state.currency || "KZT";

    const currencyAccounts = accounts.filter(
        account => account.currency === currency
    );

    const currencyTransactions = transactions.filter(
        item => item.currency === currency
    );

    const now = new Date();

    const monthlyTransactions = currencyTransactions.filter(item => {

        const date = new Date(item.transaction_date);

        return date.getFullYear() === now.getFullYear()
            && date.getMonth() === now.getMonth();
    });

    const totalBalance = currencyAccounts.reduce(

        (sum, account) => sum + Number(account.balance),

        0
    );

    const income = monthlyTransactions
        .filter(item => item.type === "income")
        .reduce((sum, item) => sum + Number(item.amount), 0);

    const expenses = monthlyTransactions
        .filter(item => item.type === "expense")
        .reduce((sum, item) => sum + Number(item.amount), 0);

    if(!["dashboard","dashboardStats"].includes(state.currentPage))return;
    const goalIds=new Set(goals.map(g=>g.account_id));
    const savings=currencyAccounts.filter(a=>goalIds.has(a.id)).reduce((s,a)=>s+Number(a.balance),0);

    const settings = state.settings || {};

    const privacy = settings.privacy_mode || false;

    const recent = [...transactions]
        .sort((a, b) =>
            new Date(b.transaction_date)
            - new Date(a.transaction_date)
        )
        .slice(0, 8);


    container.innerHTML = `

        <div class="page-heading">

            <div>

                <h1>
                    ${t("welcome")},
                    ${escapeHTML(state.user.username)}!
                </h1>

                <p>
                    ${`${L(
                        ["January","February","March","April","May","June","July","August","September","October","November","December"][now.getMonth()],
                        ["Январь","Февраль","Март","Апрель","Май","Июнь","Июль","Август","Сентябрь","Октябрь","Ноябрь","Декабрь"][now.getMonth()],
                        ["Қаңтар","Ақпан","Наурыз","Сәуір","Мамыр","Маусым","Шілде","Тамыз","Қыркүйек","Қазан","Қараша","Желтоқсан"][now.getMonth()]
                    )} ${now.getFullYear()}`}
                    · ${currency}
                </p>

            </div>

            <button id="privacy-toggle"
                    class="btn btn-secondary">

                <i data-lucide="${privacy ? "eye" : "eye-off"}"></i>

                ${privacy ? t("showBalances") : t("hideBalances")}

            </button>

        </div>


        <div class="stats-grid">

            ${settings.show_dashboard_balance !== false
                ? statCard(
                    t("totalBalance"),
                    money(totalBalance, currency),
                    "wallet"
                )
                : ""}

            ${settings.show_dashboard_income !== false
                ? statCard(
                    t("income"),
                    money(income, currency),
                    "arrow-down-left",
                    "positive"
                )
                : ""}

            ${settings.show_dashboard_expenses !== false
                ? statCard(
                    t("expenses"),
                    money(expenses, currency),
                    "arrow-up-right",
                    "negative"
                )
                : ""}

            ${statCard(
                L("Total savings","Всего накоплений","Жалпы жинақ"),
                money(savings, currency),
                "piggy-bank"
            )}

        </div>


        <div class="chart-grid">

            <div class="card">

                <div class="card-header">
                    <h3>${t("incomeExpenses")}</h3>
                    <select id="dash-period"><option value="month">${L("This month","Этот месяц","Осы ай")}</option><option value="all">${L("All time","Всё время","Барлық уақыт")}</option><option value="year">${L("This year","Этот год","Осы жыл")}</option></select><span class="badge">${currency}</span>
                </div>

                <div class="chart-container">

                    ${privacy
                        ? emptyState(t("balancesHidden"))
                        : '<canvas id="income-chart"></canvas>'}

                </div>

            </div>


            <div class="card">

                <div class="card-header">
                    <h3>${t("spendingCategories")}</h3>
                </div>

                <div class="chart-container">

                    ${privacy
                        ? emptyState(t("balancesHidden"))
                        : '<canvas id="spending-chart"></canvas>'}

                </div>

            </div>

        </div>


        <div class="page-heading">

            <h2>${t("myAccounts")}</h2>

        </div>


        <div class="cards-grid"
             style="margin-bottom:30px">

            ${accounts.length
                ? accounts.map(accountCard).join("")
                : `<div class="card">
                       ${emptyState(t("noData"))}
                   </div>`}

        </div>


        <div class="card">

            <div class="card-header">
                <h3>${t("recentTransactions")}</h3><button class="btn" id="recent-toggle">${L("Show / hide","Показать / скрыть","Көрсету / жасыру")}</button>
            </div>

            <div id="recent-body" hidden>${transactionsTable(recent)}</div>

        </div>
    `;


    document.getElementById("privacy-toggle").onclick =
        async () => {

            try {

                const current = await API.get("/settings/");

                const updated = await API.put(
                    "/settings/",
                    {
                        ...current,
                        privacy_mode: !current.privacy_mode
                    }
                );

                state.settings = updated;

                document.documentElement.dataset.privacy =
                    String(updated.privacy_mode);

                await renderDashboard(container, state);

            } catch (error) {

                window.alert(error.message);
            }
        };


    document.getElementById("recent-toggle").onclick=()=>{const b=document.getElementById("recent-body");b.hidden=!b.hidden;};
    const period=document.getElementById("dash-period");
    const redraw=()=>{const rows=period.value==="month"?monthlyTransactions:period.value==="year"?currencyTransactions.filter(x=>new Date(x.transaction_date).getFullYear()===now.getFullYear()):currencyTransactions;renderCharts(rows,categories);};
    period.onchange=redraw; redraw();

    icons();
}