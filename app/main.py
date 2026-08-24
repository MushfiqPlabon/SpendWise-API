from fastapi import FastAPI
from fastapi.responses import RedirectResponse

from app.routers import auth, transactions

main = FastAPI(title="SpendWise API")


@main.get("/")
def redirect_to_docs():
    """Redirect the root URL to the Swagger UI docs."""

    return RedirectResponse(url="/docs")


main.include_router(auth.router, prefix="/auth", tags=["auth"])
main.include_router(transactions.router, prefix="/transactions", tags=["transactions"])
