from datetime import date
from decimal import Decimal

from pydantic import BaseModel

from schemas.user_settings import Currency


class CurrencyBalance(BaseModel):

    currency: Currency

    amount: Decimal

    converted_amount: Decimal | None = None


class DashboardSummary(BaseModel):

    main_currency: Currency

    total_balance: Decimal | None

    total_income: Decimal | None
    total_expenses: Decimal | None

    net_cash_flow: Decimal | None

    total_debt: Decimal | None
    total_receivables: Decimal | None

    investment_value: Decimal | None
    investment_profit: Decimal | None

    monthly_subscriptions: Decimal | None

    total_savings: Decimal | None

    account_count: int
    transaction_count: int

    active_groups: int
    active_budgets: int
    active_savings_goals: int
    active_trips: int
    active_businesses: int

    balances_by_currency: dict[str, Decimal]

    missing_exchange_rates: list[str]


class CategoryAnalytics(BaseModel):

    category: str

    amount: Decimal

    percentage: float

    color: str


class MonthlyCashFlow(BaseModel):

    month: str

    income: Decimal
    expenses: Decimal

    net: Decimal


class DailyExpense(BaseModel):

    date: date

    amount: Decimal


class DashboardAnalyticsResponse(BaseModel):

    currency: Currency

    date_from: date
    date_to: date

    monthly_cash_flow: list[MonthlyCashFlow]

    expenses_by_category: list[CategoryAnalytics]

    daily_expenses: list[DailyExpense]

    missing_exchange_rates: list[str]


class DashboardAlert(BaseModel):

    type: str

    title: str
    message: str

    severity: str

    entity_id: int | None = None


class DashboardResponse(BaseModel):

    summary: DashboardSummary

    analytics: DashboardAnalyticsResponse

    alerts: list[DashboardAlert]