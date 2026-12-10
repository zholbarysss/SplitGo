from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

import models

from routers import (
    auth,
    groups,
    expenses,
    balances,
    settings,
    accounts,
    categories,
    transactions,
    budgets,
    savings,
    debts,
    investments,
    subscriptions,
    travel,
    smart_split,
    settlements,
    businesses,
    business_analytics,
    currency,
    dashboard,
    export,
    ai,
    receipts
)


app = FastAPI(
    title="SplitGo API",
    description=(
        "Personal Finance, Shared Finance "
        "and Business Finance Management Platform"
    ),
    version="2.0.0"
)


app.include_router(auth.router)

app.include_router(settings.router)
app.include_router(dashboard.router)

app.include_router(accounts.router)
app.include_router(categories.router)
app.include_router(transactions.router)
app.include_router(budgets.router)
app.include_router(savings.router)
app.include_router(debts.router)
app.include_router(investments.router)
app.include_router(subscriptions.router)

app.include_router(groups.router)
app.include_router(expenses.router)
app.include_router(balances.router)
app.include_router(travel.router)
app.include_router(smart_split.router)
app.include_router(settlements.router)

app.include_router(businesses.router)
app.include_router(business_analytics.router)

app.include_router(currency.router)
app.include_router(export.router)
app.include_router(ai.router)
app.include_router(receipts.router)


@app.get("/")
def home():
    return {
        "message": "Welcome to SplitGo 2.0 API!",
        "version": "2.0.0"
    }


BASE_DIR = Path(__file__).resolve().parent


app.mount(
    "/app",
    StaticFiles(
        directory=str(BASE_DIR / "frontend"),
        html=True
    ),
    name="frontend"
)