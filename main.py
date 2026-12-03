from fastapi import FastAPI
from routers import groups, expenses, balances, auth
from pathlib import Path
from fastapi.staticfiles import StaticFiles

app = FastAPI(
    title="SplitGo API",
    description="Expense sharing application",
    version="1.0.0"
)

app.include_router(groups.router)
app.include_router(expenses.router)
app.include_router(balances.router)
app.include_router(auth.router)


@app.get("/")
def home():
    return {"message": "Welcome to SplitGo API!"}
BASE_DIR = Path(__file__).resolve().parent

app.mount(
    "/app",
    StaticFiles(
        directory=str(BASE_DIR / "frontend"),
        html=True
    ),
    name="frontend"
)