const translations = {
    en: {
        planHub: "Plan",
        budgetHub: "Budget",
        profileHub: "Profile",
        dashboardStats: "Statistics",
        feed: "Feed",

        showBalances: "Show balances",
        hideBalances: "Hide balances",
        balancesHidden: "Balances hidden",
        personalAccount: "Personal account",

        overview: "Overview",
        dashboard: "Dashboard",
        personal: "Personal Finance",
        accounts: "Accounts",
        transactions: "Transactions",
        categories: "Categories",
        budgets: "Budgets",
        savings: "Savings Goals",
        debts: "Debts & Loans",
        investments: "Investments",
        subscriptions: "Subscriptions",
        shared: "Shared Finance",
        business: "Business Finance",
        businesses: "My Businesses",
        tools: "Tools",
        currency: "Currency Converter",
        ai: "AI Assistant",
        export: "Export Data",
        settings: "Settings",
        logout: "Sign Out",
        addTransaction: "Add Transaction",
        totalBalance: "Total Balance",
        income: "Income",
        expenses: "Expenses",
        netCashFlow: "Net Cash Flow",
        recentTransactions: "Recent Transactions",
        spendingCategories: "Spending by Category",
        incomeExpenses: "Income vs Expenses",
        myAccounts: "My Accounts",
        welcome: "Welcome back",
        loading: "Loading...",
        noData: "No data available",
        add: "Add",
        save: "Save",
        cancel: "Cancel",
        delete: "Delete",
        edit: "Edit",
        amount: "Amount",
        name: "Name",
        date: "Date",
        type: "Type",
        actions: "Actions"
    },

    ru: {
        planHub: "План",
        budgetHub: "Бюджет",
        profileHub: "Профиль",
        dashboardStats: "Статистика",
        feed: "Лента",

        showBalances: "Показать баланс",
        hideBalances: "Скрыть баланс",
        balancesHidden: "Баланс скрыт",
        personalAccount: "Личный аккаунт",

        overview: "Обзор",
        dashboard: "Главная",
        personal: "Личные финансы",
        accounts: "Счета",
        transactions: "Транзакции",
        categories: "Категории",
        budgets: "Бюджеты",
        savings: "Накопления",
        debts: "Долги и кредиты",
        investments: "Инвестиции",
        subscriptions: "Подписки",
        shared: "Совместные финансы",
        business: "Бизнес-финансы",
        businesses: "Мой бизнес",
        tools: "Инструменты",
        currency: "Конвертер валют",
        ai: "ИИ-ассистент",
        export: "Экспорт данных",
        settings: "Настройки",
        logout: "Выйти",
        addTransaction: "Добавить операцию",
        totalBalance: "Общий баланс",
        income: "Доходы",
        expenses: "Расходы",
        netCashFlow: "Чистый денежный поток",
        recentTransactions: "Последние операции",
        spendingCategories: "Расходы по категориям",
        incomeExpenses: "Доходы и расходы",
        myAccounts: "Мои счета",
        welcome: "С возвращением",
        loading: "Загрузка...",
        noData: "Нет данных",
        add: "Добавить",
        save: "Сохранить",
        cancel: "Отмена",
        delete: "Удалить",
        edit: "Изменить",
        amount: "Сумма",
        name: "Название",
        date: "Дата",
        type: "Тип",
        actions: "Действия"
    },

    kk: {
        planHub: "Жоспар",
        budgetHub: "Бюджет",
        profileHub: "Профиль",
        dashboardStats: "Статистика",
        feed: "Жаңалықтар",

        showBalances: "Балансты көрсету",
        hideBalances: "Балансты жасыру",
        balancesHidden: "Баланс жасырылды",
        personalAccount: "Жеке аккаунт",

        overview: "Шолу",
        dashboard: "Басты бет",
        personal: "Жеке қаржы",
        accounts: "Шоттар",
        transactions: "Транзакциялар",
        categories: "Санаттар",
        budgets: "Бюджеттер",
        savings: "Жинақтар",
        debts: "Қарыздар мен несиелер",
        investments: "Инвестициялар",
        subscriptions: "Жазылымдар",
        shared: "Ортақ қаржы",
        business: "Бизнес қаржысы",
        businesses: "Менің бизнесім",
        tools: "Құралдар",
        currency: "Валюта айырбастау",
        ai: "ЖИ көмекшісі",
        export: "Деректерді экспорттау",
        settings: "Баптаулар",
        logout: "Шығу",
        addTransaction: "Операция қосу",
        totalBalance: "Жалпы баланс",
        income: "Кіріс",
        expenses: "Шығыс",
        netCashFlow: "Таза ақша ағыны",
        recentTransactions: "Соңғы операциялар",
        spendingCategories: "Санаттар бойынша шығыс",
        incomeExpenses: "Кіріс пен шығыс",
        myAccounts: "Менің шоттарым",
        welcome: "Қош келдіңіз",
        loading: "Жүктелуде...",
        noData: "Деректер жоқ",
        add: "Қосу",
        save: "Сақтау",
        cancel: "Бас тарту",
        delete: "Жою",
        edit: "Өзгерту",
        amount: "Сома",
        name: "Атауы",
        date: "Күні",
        type: "Түрі",
        actions: "Әрекеттер"
    }
};

let currentLanguage =
    localStorage.getItem("splitgo_language") || "en";

export function t(key) {
    return translations[currentLanguage]?.[key]
        || translations.en[key]
        || key;
}

export function setLanguage(language) {

    if (!translations[language]) {
        language = "en";
    }

    currentLanguage = language;

    localStorage.setItem(
        "splitgo_language",
        language
    );

    document.documentElement.lang = language;
}

export function getLanguage() {
    return currentLanguage;
}

export function translatePage() {

    document.querySelectorAll("[data-i18n]")
        .forEach(element => {

            const key = element.dataset.i18n;

            element.textContent = t(key);
        });
}