const API_URL = window.location.origin;

let token = sessionStorage.getItem("access_token");
let currentUser = null;
let selectedGroup = null;
let currentExpenses = [];
let editingExpenseId = null;
let notificationTimer = null;

const $ = (id) => document.getElementById(id);


// ==============================
// Notifications
// ==============================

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


// ==============================
// API Requests
// ==============================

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
        method: method,
        headers: headers
    };

    if (data !== null) {
        if (formData) {
            headers["Content-Type"] =
                "application/x-www-form-urlencoded";

            options.body = new URLSearchParams(data);

        } else {
            headers["Content-Type"] = "application/json";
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
            throw new Error("Session expired. Please log in again.");
        }

        let message = result?.detail || "Request failed";

        if (Array.isArray(message)) {
            message = message.map(item => item.msg).join(", ");
        }

        throw new Error(
            typeof message === "string"
                ? message
                : "Request failed"
        );
    }

    return result;
}


// ==============================
// Authentication Tabs
// ==============================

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


// ==============================
// Registration
// ==============================

$("register-form").addEventListener("submit", async (event) => {

    event.preventDefault();

    const data = {
        username: $("register-username").value.trim(),
        email: $("register-email").value.trim(),
        password: $("register-password").value
    };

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
    }
});


// ==============================
// Login
// ==============================

$("login-form").addEventListener("submit", async (event) => {

    event.preventDefault();

    const data = {
        username: $("login-username").value.trim(),
        password: $("login-password").value
    };

    try {
        const result = await apiRequest(
            "/auth/login",
            "POST",
            data,
            true,
            false
        );

        token = result.access_token;

        sessionStorage.setItem("access_token", token);

        await loadCurrentUser();

        $("login-form").reset();

        notify("Login successful!");

    } catch (error) {
        notify(error.message, true);
    }
});


// ==============================
// Current User
// ==============================

async function loadCurrentUser() {

    currentUser = await apiRequest("/auth/me");

    $("username-display").textContent =
        currentUser.username;

    $("auth-section").classList.add("hidden");
    $("dashboard").classList.remove("hidden");
    $("user-menu").classList.remove("hidden");

    await loadDashboard();
}


// ==============================
// Logout
// ==============================

function logout(showMessage = true) {

    token = null;
    currentUser = null;
    selectedGroup = null;
    currentExpenses = [];

    sessionStorage.removeItem("access_token");

    resetExpenseForm();

    $("dashboard").classList.add("hidden");
    $("user-menu").classList.add("hidden");
    $("group-details").classList.add("hidden");

    $("groups-list").replaceChildren();
    $("expenses-list").replaceChildren();
    $("balances-list").replaceChildren();

    $("auth-section").classList.remove("hidden");

    showLogin();

    if (showMessage) {
        notify("Logged out successfully.");
    }
}

$("logout-button").addEventListener("click", () => {
    logout();
});


// ==============================
// Helper Functions
// ==============================

function formatMoney(amount) {
    return new Intl.NumberFormat("en-US", {
        maximumFractionDigits: 2
    }).format(Number(amount)) + " ₸";
}

function createElement(tag, text, className = "") {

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


// ==============================
// Dashboard
// ==============================

async function loadDashboard() {

    const [groups, expenses] = await Promise.all([
        apiRequest("/groups/"),
        apiRequest("/expenses/")
    ]);

    $("total-groups").textContent = groups.length;

    $("total-expenses").textContent = expenses.length;

    const totalAmount = expenses.reduce(
        (sum, expense) => sum + Number(expense.amount),
        0
    );

    $("total-amount").textContent =
        formatMoney(totalAmount);

    renderGroups(groups);
}


// ==============================
// Create Group
// ==============================

$("group-form").addEventListener("submit", async (event) => {

    event.preventDefault();

    const members = [
        ...new Set(
            $("group-members").value
                .split(",")
                .map(name => name.trim())
                .filter(Boolean)
        )
    ];

    const name = $("group-name").value.trim();

    if (!name || members.length === 0) {
        notify("Enter a group name and members.", true);
        return;
    }

    const data = {
        name: name,
        members: members
    };

    try {
        await apiRequest(
            "/groups/",
            "POST",
            data
        );

        $("group-form").reset();

        notify("Group created successfully!");

        await loadDashboard();

    } catch (error) {
        notify(error.message, true);
    }
});


// ==============================
// Display Groups
// ==============================

function renderGroups(groups) {

    const container = $("groups-list");

    container.replaceChildren();

    if (groups.length === 0) {

        container.appendChild(
            createElement(
                "p",
                "You have no groups yet.",
                "empty"
            )
        );

        return;
    }

    groups.forEach(group => {

        const item = createElement(
            "div",
            "",
            "group-item"
        );

        const title = createElement("h3", group.name);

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


// ==============================
// Open Group
// ==============================

async function openGroup(groupId) {

    try {
        const group = await apiRequest(
            `/groups/${groupId}`
        );

        selectedGroup = group;

        resetExpenseForm();

        $("selected-group-name").textContent =
            selectedGroup.name;

        $("selected-group-members").textContent =
            `Members: ${selectedGroup.members.join(", ")}`;

        const payerSelect = $("expense-payer");

        payerSelect.replaceChildren();

        selectedGroup.members.forEach(member => {

            const option = document.createElement("option");

            option.value = member;
            option.textContent = member;

            payerSelect.appendChild(option);
        });

        $("group-details").classList.remove("hidden");

        await refreshGroup();

    } catch (error) {
        notify(error.message, true);
    }
}


// ==============================
// Close Group
// ==============================

$("close-group").addEventListener("click", () => {

    selectedGroup = null;
    currentExpenses = [];

    resetExpenseForm();

    $("group-details").classList.add("hidden");
});


// ==============================
// Delete Group
// ==============================

async function deleteGroup(groupId) {

    const confirmed = confirm(
        "Delete this group and all its expenses?"
    );

    if (!confirmed) {
        return;
    }

    try {
        await apiRequest(
            `/groups/${groupId}`,
            "DELETE"
        );

        if (selectedGroup?.id === groupId) {

            selectedGroup = null;
            currentExpenses = [];

            resetExpenseForm();

            $("group-details").classList.add("hidden");
        }

        notify("Group deleted.");

        await loadDashboard();

    } catch (error) {
        notify(error.message, true);
    }
}


// ==============================
// Add or Update Expense
// ==============================

$("expense-form").addEventListener("submit", async (event) => {

    event.preventDefault();

    if (!selectedGroup) {
        return;
    }

    const data = {
        title: $("expense-title").value.trim(),
        amount: Number($("expense-amount").value),
        paid_by: $("expense-payer").value
    };

    if (!data.title || !Number.isFinite(data.amount) || data.amount <= 0) {
        notify("Enter a valid title and amount.", true);
        return;
    }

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
    }
});


// ==============================
// Refresh Selected Group
// ==============================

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


// ==============================
// Display Expenses
// ==============================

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


// ==============================
// Edit Expense
// ==============================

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


// ==============================
// Reset Expense Form
// ==============================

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


// ==============================
// Delete Expense
// ==============================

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

        notify("Expense deleted.");

        await refreshGroup();

        await loadDashboard();

    } catch (error) {
        notify(error.message, true);
    }
}


// ==============================
// Display Balances
// ==============================

function renderBalances(result) {

    const container = $("balances-list");

    container.replaceChildren();

    const balances = result.balances;

    if (!balances || Object.keys(balances).length === 0) {

        container.appendChild(
            createElement(
                "p",
                "No balances available.",
                "empty"
            )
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

        info.append(amountElement, statusElement);

        row.append(member, info);

        container.appendChild(row);
    });
}


// ==============================
// Initialize Application
// ==============================

async function initialize() {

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