from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import and_
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models import Transaction, User
from app.schemas import (
    TransactionCreate,
    TransactionResponse,
    TransactionUpdate,
)

router = APIRouter(dependencies=[Depends(get_current_user)])

DbSession = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[User, Depends(get_current_user)]


@router.post(
    "/", response_model=TransactionResponse, status_code=status.HTTP_201_CREATED
)
def create_transaction(
    transaction: TransactionCreate,
    db: DbSession,
    current_user: CurrentUser,
):
    """Create a transaction owned by the current user."""

    data = transaction.model_dump()
    data["owner_id"] = current_user.id
    db_transaction = Transaction(**data)
    db.add(db_transaction)
    db.commit()
    db.refresh(db_transaction)
    return db_transaction


@router.get("/", response_model=list[TransactionResponse])
def list_transactions(
    db: DbSession,
    current_user: CurrentUser,
):
    """List all transactions for the current user."""

    return db.query(Transaction).filter(Transaction.owner_id == current_user.id).all()


@router.get("/filter", response_model=list[TransactionResponse])
def filter_transactions(
    db: DbSession,
    current_user: CurrentUser,
    type: str | None = Query(default=None),
    category: str | None = Query(default=None),
    minimum_amount: float | None = Query(default=None, gt=0),
    maximum_amount: float | None = Query(default=None, gt=0),
):
    """Return transactions filtered by type, category, and amount range."""

    query = db.query(Transaction).filter(Transaction.owner_id == current_user.id)

    filters = []
    if type:
        filters.append(Transaction.type == type)
    if category:
        filters.append(Transaction.category == category)
    if minimum_amount is not None:
        filters.append(Transaction.amount >= minimum_amount)
    if maximum_amount is not None:
        filters.append(Transaction.amount <= maximum_amount)

    if filters:
        query = query.filter(and_(*filters))

    return query.all()


@router.get("/{transaction_id}", response_model=TransactionResponse)
def get_transaction(
    transaction_id: int,
    db: DbSession,
    current_user: CurrentUser,
):
    """Retrieve a single transaction by ID, ensuring ownership."""

    transaction = db.query(Transaction).filter(Transaction.id == transaction_id).first()
    if not transaction or transaction.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Transaction not found"
        )
    return transaction


@router.put("/{transaction_id}", response_model=TransactionResponse)
def update_transaction(
    transaction_id: int,
    transaction_update: TransactionUpdate,
    db: DbSession,
    current_user: CurrentUser,
):
    """Update a transaction owned by the current user."""

    transaction = db.query(Transaction).filter(Transaction.id == transaction_id).first()
    if not transaction or transaction.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Transaction not found"
        )

    update_data = transaction_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(transaction, field, value)

    db.commit()
    db.refresh(transaction)
    return transaction


@router.delete("/{transaction_id}", status_code=status.HTTP_200_OK)
def delete_transaction(
    transaction_id: int,
    db: DbSession,
    current_user: CurrentUser,
):
    """Delete a transaction owned by the current user."""

    transaction = db.query(Transaction).filter(Transaction.id == transaction_id).first()
    if not transaction or transaction.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Transaction not found"
        )

    db.delete(transaction)
    db.commit()
    return {"message": "Transaction deleted successfully"}
