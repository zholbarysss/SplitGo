// ========================================
// SPLITGO 2.0 — APPLICATION STATE
// ========================================

const API_URL = window.location.origin;

let token = sessionStorage.getItem("access_token");

let currentUser = null;
let selectedGroup = null;

let currentExpenses = [];
let allGroups = [];
let allExpenses = [];

let editingExpenseId = null;
let notificationTimer = null;

let spendingChart = null;
let distributionChart = null;

let currentPage = "overview";

const $ = (id) => document.getElementById(id);


// ========================================
// MODULE CONFIGURATION
// ========================================

const modules = {

    transactions: {
        title: "Transactions",
        description: "Manage your personal income and expenses."
    },

    accounts: {
        title: "Accounts",
        description: "Manage bank accounts, cash and financial balances."
    },

    budgets: {
        title: "Budgets",
        description: "Plan your monthly spending and track budget limits."
    },

    savings: {
        title: "Savings Goals",
        description: "Create financial goals and track your progress."
    },

    debts: {
        title: "Debts",
        description: "Manage loans, installments and personal debts."
    },

    investments: {
        title: "Investments",
        description: "Track your investment portfolio and returns."
    },

    subscriptions: {
        title: "Subscriptions",
        description: "Manage recurring payments and monthly subscriptions."
    },

    travel: {
        title: "Travel Finance",
        description: "Plan travel budgets and share travel expenses."
    },

    settlements: {
        title: "Settle Up",
        description: "Calculate and settle outstanding group debts."
    },

    businesses: {
        title: "My Businesses",
        description: "Manage businesses, revenue, expenses and capital."
    },

    partners: {
        title: "Partners",
        description: "Manage business partners and ownership percentages."
    },

    profits: {
        title: "Profit Distribution",
        description: "Distribute business profits between partners."
    },

    analytics: {
        title: "Analytics",
        description: "Analyze your financial performance and spending habits."
    },

    calculators: {
        title: "Financial Calculators",
        description: "Calculate deposits, loans and investment returns."
    },

    assistant: {
        title: "AI Assistant",
        description: "Get intelligent insights about your finances."
    },

    scanner: {
        title: "Receipt Scanner",
        description: "Scan receipts and extract expense information."
    },

    profile: {
        title: "Profile",
        description: "Manage your personal account information."
    },

    settings: {
        title: "Settings",
        description: "Customize your SplitGo experience."
    }

};


// ========================================
// ICONS
// ========================================

function initializeIcons() {

    if (window.lucide) {
        window.lucide.createIcons();
    }

}


// ========================================
// NOTIFICATIONS
// ========================================

function notify(message, isError = false) {

    const notification = $("notification");

    notification.textContent = message;

    notification.classList.remove("hidden");

    notification.classList.toggle("error", isError);

    clearTimeout(notificationTimer);

    notificationTimer = setTimeout(() => {

        notification.classList.add("hidden");

    }, 4000);

}


// ========================================
// API REQUESTS
// ========================================

async function apiRequest(
    endpoint,
    method = "GET",
    data = null,
    formData = false,
    authenticated = true
) {

    const headers = {};

    if (authenticated && token) {

        headers["Authorization"] = `Bearer ${token}`;

    }

    const options = {
        method,
        headers
    };

    if (data !== null) {

        if (formData) {

            headers["Content-Type"] =
                "application/x-www-form-urlencoded";

            options.body = new URLSearchParams(data);

        } else {

            headers["Content-Type"] =
                "application/json";

            options.body = JSON.stringify(data);

        }

    }

    const response = await fetch(
        `${API_URL}${endpoint}`,
        options
    );

    const text = await response.text();

    let result = null;

    if (text) {

        try {

            result = JSON.parse(text);

        } catch {

            result = text;

        }

    }

    if (!response.ok) {

        if (response.status === 401 && authenticated) {

            logout(false);

            throw new Error(
                "Session expired. Please log in again."
            );

        }

        let message = result?.detail || "Request failed";

        if (Array.isArray(message)) {

            message = message
                .map(item => item.msg)
                .join(", ");

        }

        throw new Error(

            typeof message === "string"
                ? message
                : "Request failed"

        );

    }

    return result;

}


// ========================================
// HELPER FUNCTIONS
// ========================================

function formatMoney(amount) {

    return new Intl.NumberFormat("en-US", {

        maximumFractionDigits: 2

    }).format(Number(amount)) + " ₸";

}


function createElement(tag, text = "", className = "") {

    const element = document.createElement(tag);

    element.textContent = text;

    if (className) {

        element.className = className;

    }

    return element;

}


function createButton(text, handler, className = "") {

    const button = createElement(
        "button",
        text,
        className
    );

    button.type = "button";

    button.addEventListener("click", handler);

    return button;

}


function showEmpty(container, message) {

    container.replaceChildren();

    container.appendChild(

        createElement(
            "p",
            message,
            "empty"
        )

    );

}


function displayDate() {

    $("current-date").textContent =
        new Intl.DateTimeFormat("en-US", {

            weekday: "short",
            month: "long",
            day: "numeric",
            year: "numeric"

        }).format(new Date());

}


// ========================================
// NAVIGATION
// ========================================

function navigateTo(page) {

    if (!currentUser) {

        return;

    }

    if (
        page !== "overview" &&
        page !== "groups" &&
        !modules[page]
    ) {

        return;

    }

    currentPage = page;

    document.querySelectorAll(".page")
        .forEach(section => {

            section.classList.add("hidden");

        });

    document.querySelectorAll("[data-page]")
        .forEach(button => {

            button.classList.toggle(

                "active",
                button.dataset.page === page

            );

        });

    if (page === "overview") {

        $("page-overview").classList.remove("hidden");

        $("page-title").textContent = "Dashboard";

        requestAnimationFrame(() => {

            renderCharts(allGroups, allExpenses);

        });

    } else if (page === "groups") {

        $("page-groups").classList.remove("hidden");

        $("page-title").textContent = "My Groups";

    } else {

        const module = modules[page];

        $("page-module").classList.remove("hidden");

        $("page-title").textContent = module.title;

        $("module-title").textContent = module.title;

        $("module-description").textContent =
            module.description;

    }

    document.body.classList.remove("sidebar-open");

    window.scrollTo({

        top: 0,
        behavior: "instant"

    });

    initializeIcons();

}


document.querySelectorAll("[data-page]")
    .forEach(button => {

        button.addEventListener("click", () => {

            navigateTo(button.dataset.page);

        });

    });


document.querySelectorAll("[data-go]")
    .forEach(button => {

        button.addEventListener("click", () => {

            navigateTo(button.dataset.go);

        });

    });


// ========================================
// SIDEBAR
// ========================================

$("menu-toggle").addEventListener("click", () => {

    if (window.innerWidth <= 768) {

        document.body.classList.toggle("sidebar-open");

    } else {

        document.body.classList.toggle(
            "sidebar-collapsed"
        );

    }

});


document.addEventListener("click", (event) => {

    if (

        window.innerWidth <= 768 &&
        document.body.classList.contains("sidebar-open") &&
        !$("sidebar").contains(event.target) &&
        !$("menu-toggle").contains(event.target)

    ) {

        document.body.classList.remove("sidebar-open");

    }

});


window.addEventListener("resize", () => {

    if (window.innerWidth > 768) {

        document.body.classList.remove("sidebar-open");

    } else {

        document.body.classList.remove("sidebar-collapsed");

    }

});


// ========================================
// AUTHENTICATION TABS
// ========================================

function showLogin() {

    $("login-form").classList.remove("hidden");

    $("register-form").classList.add("hidden");

    $("login-tab").classList.add("active");

    $("register-tab").classList.remove("active");

}


function showRegister() {

    $("register-form").classList.remove("hidden");

    $("login-form").classList.add("hidden");

    $("register-tab").classList.add("active");

    $("login-tab").classList.remove("active");

}


$("login-tab").addEventListener("click", showLogin);

$("register-tab").addEventListener("click", showRegister);


// ========================================
// REGISTRATION
// ========================================

$("register-form").addEventListener(
    "submit",
    async (event) => {

        event.preventDefault();

        const data = {

            username: $("register-username").value.trim(),

            email: $("register-email").value.trim(),

            password: $("register-password").value

        };

        const button = event.target.querySelector(
            'button[type="submit"]'
        );

        button.disabled = true;

        try {

            await apiRequest(
                "/auth/register",
                "POST",
                data,
                false,
                false
            );

            notify("Account created successfully!");

            $("login-username").value = data.username;

            $("register-form").reset();

            showLogin();

        } catch (error) {

            notify(error.message, true);

        } finally {

            button.disabled = false;

        }

    }
);


// ========================================
// LOGIN
// ========================================

$("login-form").addEventListener(
    "submit",
    async (event) => {

        event.preventDefault();

        const data = {

            username: $("login-username").value.trim(),

            password: $("login-password").value

        };

        const button = event.target.querySelector(
            'button[type="submit"]'
        );

        button.disabled = true;

        try {

            const result = await apiRequest(
                "/auth/login",
                "POST",
                data,
                true,
                false
            );

            token = result.access_token;

            sessionStorage.setItem(
                "access_token",
                token
            );

            await loadCurrentUser();

            $("login-form").reset();

            notify("Login successful!");

        } catch (error) {

            logout(false);

            notify(error.message, true);

        } finally {

            button.disabled = false;

        }

    }
);


// ========================================
// CURRENT USER
// ========================================

async function loadCurrentUser() {

    currentUser = await apiRequest("/auth/me");

    $("username-display").textContent =
        currentUser.username;

    $("welcome-username").textContent =
        currentUser.username;

    $("auth-section").classList.add("hidden");

    $("dashboard").classList.remove("hidden");

    $("user-menu").classList.remove("hidden");

    navigateTo("overview");

    await loadDashboard();

}


// ========================================
// LOGOUT
// ========================================

function logout(showMessage = true) {

    token = null;

    currentUser = null;

    selectedGroup = null;

    currentExpenses = [];

    allGroups = [];

    allExpenses = [];

    currentPage = "overview";

    sessionStorage.removeItem("access_token");

    resetExpenseForm();

    destroyCharts();

    $("dashboard").classList.add("hidden");

    $("user-menu").classList.add("hidden");

    $("group-details").classList.add("hidden");

    $("groups-list").replaceChildren();

    $("expenses-list").replaceChildren();

    $("balances-list").replaceChildren();

    $("dashboard-groups").replaceChildren();

    $("recent-transactions").replaceChildren();

    $("group-form").reset();

    $("expense-payer").replaceChildren();

    $("username-display").textContent = "";

    $("welcome-username").textContent = "User";

    $("total-groups").textContent = "0";

    $("total-expenses").textContent = "0";

    $("total-amount").textContent = "0 ₸";

    $("auth-section").classList.remove("hidden");

    document.body.classList.remove(
        "sidebar-open",
        "sidebar-collapsed"
    );

    showLogin();

    if (showMessage) {

        notify("Logged out successfully.");

    }

}


$("logout-button").addEventListener("click", () => {

    logout();

});


// ========================================
// DASHBOARD
// ========================================

async function loadDashboard() {

    const requestToken = token;

    const [groups, expenses] = await Promise.all([

        apiRequest("/groups/"),

        apiRequest("/expenses/")

    ]);

    if (!token || token !== requestToken) {

        return;

    }

    allGroups = groups;

    allExpenses = expenses;

    $("total-groups").textContent = groups.length;

    $("total-expenses").textContent = expenses.length;

    const totalAmount = expenses.reduce(

        (sum, expense) => sum + Number(expense.amount),

        0

    );

    $("total-amount").textContent =
        formatMoney(totalAmount);

    renderGroups(groups);

    renderDashboardGroups(groups, expenses);

    renderRecentTransactions(groups, expenses);

    if (currentPage === "overview") {

        renderCharts(groups, expenses);

    }

}


// ========================================
// DASHBOARD GROUPS
// ========================================

function renderDashboardGroups(groups, expenses) {

    const container = $("dashboard-groups");

    container.replaceChildren();

    if (groups.length === 0) {

        showEmpty(
            container,
            "You have no active groups yet."
        );

        return;

    }

    groups.slice(0, 5).forEach(group => {

        const total = expenses

            .filter(expense => expense.group_id === group.id)

            .reduce(

                (sum, expense) =>
                    sum + Number(expense.amount),

                0

            );

        const item = createElement(
            "div",
            "",
            "dashboard-group-item"
        );

        const avatar = createElement(

            "div",

            group.name.slice(0, 2).toUpperCase(),

            "group-avatar"

        );

        const summary = createElement(
            "div",
            "",
            "group-summary"
        );

        const name = createElement(
            "h3",
            group.name
        );

        const members = createElement(

            "p",

            `${group.members.length} members`

        );

        const amount = createElement(

            "span",

            formatMoney(total),

            "group-total"

        );

        summary.append(name, members);

        const openButton = createButton(

            "Open",

            () => {

                navigateTo("groups");

                openGroup(group.id);

            },

            "secondary"

        );

        item.append(
            avatar,
            summary,
            amount,
            openButton
        );

        container.appendChild(item);

    });

}


// ========================================
// RECORDED TRANSACTIONS
// ========================================

function renderRecentTransactions(groups, expenses) {

    const container = $("recent-transactions");

    container.replaceChildren();

    if (expenses.length === 0) {

        const row = document.createElement("tr");

        const cell = createElement(

            "td",

            "No transactions yet.",

            "empty"

        );

        cell.colSpan = 3;

        row.appendChild(cell);

        container.appendChild(row);

        return;

    }

    const groupNames = new Map(

        groups.map(group => [

            group.id,

            group.name

        ])

    );

    const recent = [...expenses]

        .sort((a, b) => b.id - a.id)

        .slice(0, 6);

    recent.forEach(expense => {

        const row = document.createElement("tr");

        const title = createElement(

            "td",

            expense.title

        );

        const group = createElement(

            "td",

            groupNames.get(expense.group_id) || "Unknown"

        );

        const amount = createElement(

            "td",

            formatMoney(expense.amount),

            "negative"

        );

        row.append(title, group, amount);

        container.appendChild(row);

    });

}


// ========================================
// CHARTS
// ========================================

function destroyCharts() {

    if (spendingChart) {

        spendingChart.destroy();

        spendingChart = null;

    }

    if (distributionChart) {

        distributionChart.destroy();

        distributionChart = null;

    }

}


function renderCharts(groups, expenses) {

    destroyCharts();

    if (!window.Chart) {

        return;

    }

    const labels = groups.map(group => group.name);

    const amounts = groups.map(group => {

        return expenses

            .filter(

                expense => expense.group_id === group.id

            )

            .reduce(

                (sum, expense) =>
                    sum + Number(expense.amount),

                0

            );

    });

    const colors = [

        "#7040ff",
        "#a78bfa",
        "#4d91ff",
        "#22b983",
        "#f5a623",
        "#ef6464",
        "#ec4899",
        "#06b6d4"

    ];

    const chartColors = groups.map(

        (_, index) => colors[index % colors.length]

    );

    const hasData = amounts.some(amount => amount > 0);

    Chart.defaults.font.family = "Inter, Arial, sans-serif";

    Chart.defaults.color = "#9292a8";


    // Bar Chart

    spendingChart = new Chart(

        $("spending-chart"),

        {

            type: "bar",

            data: {

                labels: labels.length
                    ? labels
                    : ["No groups"],

                datasets: [{

                    label: "Group expenses",

                    data: amounts.length
                        ? amounts
                        : [0],

                    backgroundColor: "#7040ff",

                    hoverBackgroundColor: "#5024d8",

                    borderRadius: 8,

                    maxBarThickness: 45

                }]

            },

            options: {

                responsive: true,

                maintainAspectRatio: false,

                plugins: {

                    legend: {

                        display: false

                    },

                    tooltip: {

                        callbacks: {

                            label: context =>

                                formatMoney(context.raw)

                        }

                    }

                },

                scales: {

                    y: {

                        beginAtZero: true,

                        grid: {

                            color: "#ececf4"

                        },

                        ticks: {

                            callback: value =>

                                Number(value).toLocaleString()

                        }

                    },

                    x: {

                        grid: {

                            display: false

                        }

                    }

                }

            }

        }

    );


    // Doughnut Chart

    distributionChart = new Chart(

        $("distribution-chart"),

        {

            type: "doughnut",

            data: {

                labels: hasData

                    ? labels

                    : ["No expenses"],

                datasets: [{

                    data: hasData

                        ? amounts

                        : [1],

                    backgroundColor: hasData

                        ? chartColors

                        : ["#ececf4"],

                    borderWidth: 0,

                    hoverOffset: hasData ? 8 : 0

                }]

            },

            options: {

                responsive: true,

                maintainAspectRatio: false,

                cutout: "72%",

                plugins: {

                    legend: {

                        position: "bottom",

                        labels: {

                            usePointStyle: true,

                            padding: 18,

                            font: {

                                size: 11

                            }

                        }

                    },

                    tooltip: {

                        enabled: hasData,

                        callbacks: {

                            label: context => {

                                const total = amounts.reduce(

                                    (sum, value) => sum + value,

                                    0

                                );

                                const percentage = total

                                    ? (context.raw / total * 100)
                                        .toFixed(1)

                                    : 0;

                                return (

                                    `${context.label}: ` +

                                    `${formatMoney(context.raw)} ` +

                                    `(${percentage}%)`

                                );

                            }

                        }

                    }

                }

            }

        }

    );

}


// ========================================
// CREATE GROUP
// ========================================

$("group-form").addEventListener(
    "submit",
    async (event) => {

        event.preventDefault();

        const name = $("group-name").value.trim();

        const members = [

            ...new Set(

                $("group-members").value

                    .split(",")

                    .map(name => name.trim())

                    .filter(Boolean)

            )

        ];

        if (!name || members.length === 0) {

            notify(
                "Enter a group name and members.",
                true
            );

            return;

        }

        const button = event.target.querySelector(
            'button[type="submit"]'
        );

        button.disabled = true;

        try {

            await apiRequest(

                "/groups/",

                "POST",

                { name, members }

            );

            $("group-form").reset();

            notify("Group created successfully!");

            await loadDashboard();

        } catch (error) {

            notify(error.message, true);

        } finally {

            button.disabled = false;

        }

    }
);


// ========================================
// DISPLAY GROUPS
// ========================================

function renderGroups(groups) {

    const container = $("groups-list");

    container.replaceChildren();

    if (groups.length === 0) {

        showEmpty(
            container,
            "You have no groups yet."
        );

        return;

    }

    groups.forEach(group => {

        const item = createElement(
            "div",
            "",
            "group-item"
        );

        const title = createElement(
            "h3",
            group.name
        );

        const members = createElement(

            "p",

            `Members: ${group.members.join(", ")}`

        );

        const actions = createElement(
            "div",
            "",
            "group-actions"
        );

        const openButton = createButton(

            "Open Group",

            () => openGroup(group.id)

        );

        const deleteButton = createButton(

            "Delete",

            () => deleteGroup(group.id),

            "danger"

        );

        actions.append(openButton, deleteButton);

        item.append(title, members, actions);

        container.appendChild(item);

    });

}


// ========================================
// OPEN GROUP
// ========================================

async function openGroup(groupId) {

    try {

        const group = await apiRequest(
            `/groups/${groupId}`
        );

        selectedGroup = group;

        currentExpenses = [];

        resetExpenseForm();

        $("selected-group-name").textContent =
            group.name;

        $("selected-group-members").textContent =
            `Members: ${group.members.join(", ")}`;

        const payerSelect = $("expense-payer");

        payerSelect.replaceChildren();

        group.members.forEach(member => {

            const option = document.createElement("option");

            option.value = member;

            option.textContent = member;

            payerSelect.appendChild(option);

        });

        $("expenses-list").replaceChildren();

        $("balances-list").replaceChildren();

        $("group-details").classList.remove("hidden");

        await refreshGroup();

        $("group-details").scrollIntoView({

            behavior: "smooth",

            block: "start"

        });

    } catch (error) {

        notify(error.message, true);

    }

}


// ========================================
// CLOSE GROUP
// ========================================

function closeGroup() {

    selectedGroup = null;

    currentExpenses = [];

    resetExpenseForm();

    $("group-details").classList.add("hidden");

}


$("close-group").addEventListener(
    "click",
    closeGroup
);


// ========================================
// DELETE GROUP
// ========================================

async function deleteGroup(groupId) {

    if (!confirm(
        "Delete this group and all its expenses?"
    )) {

        return;

    }

    try {

        await apiRequest(

            `/groups/${groupId}`,

            "DELETE"

        );

        if (selectedGroup?.id === groupId) {

            closeGroup();

        }

        notify("Group deleted successfully.");

        await loadDashboard();

    } catch (error) {

        notify(error.message, true);

    }

}


// ========================================
// ADD OR UPDATE EXPENSE
// ========================================

$("expense-form").addEventListener(
    "submit",
    async (event) => {

        event.preventDefault();

        if (!selectedGroup) {

            return;

        }

        const data = {

            title: $("expense-title").value.trim(),

            amount: Number($("expense-amount").value),

            paid_by: $("expense-payer").value

        };

        if (

            !data.title ||

            !Number.isFinite(data.amount) ||

            data.amount <= 0 ||

            !data.paid_by

        ) {

            notify(
                "Enter valid expense information.",
                true
            );

            return;

        }

        const button = $("expense-submit");

        button.disabled = true;

        try {

            if (editingExpenseId !== null) {

                await apiRequest(

                    `/expenses/${editingExpenseId}`,

                    "PATCH",

                    data

                );

                notify("Expense updated successfully!");

            } else {

                data.group_id = selectedGroup.id;

                await apiRequest(

                    "/expenses/",

                    "POST",

                    data

                );

                notify("Expense added successfully!");

            }

            resetExpenseForm();

            await refreshGroup();

            await loadDashboard();

        } catch (error) {

            notify(error.message, true);

        } finally {

            button.disabled = false;

        }

    }
);


// ========================================
// REFRESH GROUP
// ========================================

async function refreshGroup() {

    if (!selectedGroup) {

        return;

    }

    const groupId = selectedGroup.id;

    const [expenses, balances] = await Promise.all([

        apiRequest(
            `/expenses/?group_id=${groupId}`
        ),

        apiRequest(
            `/balances/${groupId}`
        )

    ]);

    if (selectedGroup?.id !== groupId) {

        return;

    }

    currentExpenses = expenses;

    renderExpenses(expenses);

    renderBalances(balances);

}


// ========================================
// DISPLAY EXPENSES
// ========================================

function renderExpenses(expenses) {

    const container = $("expenses-list");

    container.replaceChildren();

    if (expenses.length === 0) {

        const row = document.createElement("tr");

        const cell = createElement(

            "td",

            "No expenses yet.",

            "empty"

        );

        cell.colSpan = 4;

        row.appendChild(cell);

        container.appendChild(row);

        return;

    }

    expenses.forEach(expense => {

        const row = document.createElement("tr");

        const title = createElement(

            "td",

            expense.title

        );

        const amount = createElement(

            "td",

            formatMoney(expense.amount)

        );

        const payer = createElement(

            "td",

            expense.paid_by

        );

        const actions = document.createElement("td");

        const editButton = createButton(

            "Edit",

            () => editExpense(expense.id),

            "secondary"

        );

        const deleteButton = createButton(

            "Delete",

            () => deleteExpense(expense.id),

            "danger"

        );

        actions.append(editButton, deleteButton);

        row.append(title, amount, payer, actions);

        container.appendChild(row);

    });

}


// ========================================
// EDIT EXPENSE
// ========================================

function editExpense(expenseId) {

    const expense = currentExpenses.find(

        item => item.id === expenseId

    );

    if (!expense) {

        return;

    }

    editingExpenseId = expenseId;

    $("expense-title").value = expense.title;

    $("expense-amount").value = expense.amount;

    $("expense-payer").value = expense.paid_by;

    $("expense-form-title").textContent =
        "Edit Expense";

    $("expense-submit").textContent =
        "Save Changes";

    $("cancel-edit").classList.remove("hidden");

    $("expense-form").scrollIntoView({

        behavior: "smooth"

    });

}


// ========================================
// RESET EXPENSE FORM
// ========================================

function resetExpenseForm() {

    editingExpenseId = null;

    $("expense-form").reset();

    $("expense-form-title").textContent =
        "Add Expense";

    $("expense-submit").textContent =
        "Add Expense";

    $("cancel-edit").classList.add("hidden");

}


$("cancel-edit").addEventListener(

    "click",

    resetExpenseForm

);


// ========================================
// DELETE EXPENSE
// ========================================

async function deleteExpense(expenseId) {

    if (!confirm("Delete this expense?")) {

        return;

    }

    try {

        await apiRequest(

            `/expenses/${expenseId}`,

            "DELETE"

        );

        if (editingExpenseId === expenseId) {

            resetExpenseForm();

        }

        notify("Expense deleted successfully.");

        await refreshGroup();

        await loadDashboard();

    } catch (error) {

        notify(error.message, true);

    }

}


// ========================================
// DISPLAY BALANCES
// ========================================

function renderBalances(result) {

    const container = $("balances-list");

    container.replaceChildren();

    const balances = result.balances;

    if (!balances || Object.keys(balances).length === 0) {

        showEmpty(

            container,

            "No balances available."

        );

        return;

    }

    Object.entries(balances).forEach(([name, value]) => {

        const amount = Number(value);

        const row = createElement(

            "div",

            "",

            "balance-item"

        );

        const member = createElement(

            "span",

            name

        );

        const info = createElement(

            "div",

            "",

            "balance-info"

        );

        let status;

        let className;

        if (amount > 0) {

            status = "Should receive";

            className = "positive";

        } else if (amount < 0) {

            status = "Should pay";

            className = "negative";

        } else {

            status = "Settled";

            className = "neutral";

        }

        const amountElement = createElement(

            "span",

            formatMoney(Math.abs(amount)),

            className

        );

        const statusElement = createElement(

            "small",

            status

        );

        info.append(

            amountElement,

            statusElement

        );

        row.append(member, info);

        container.appendChild(row);

    });

}


// ========================================
// INITIALIZATION
// ========================================

async function initialize() {

    displayDate();

    initializeIcons();

    if (token) {

        try {

            await loadCurrentUser();

        } catch (error) {

            logout(false);

            notify(error.message, true);

        }

    }

}


initialize();