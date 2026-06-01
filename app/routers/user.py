from fastapi import FastAPI, Response, status, HTTPException, Depends, APIRouter
from .. import schemas, utils, models
from ..database import get_db
from sqlalchemy.orm import Session
from typing import List

router = APIRouter(
  prefix="/users",
  tags=["Users"]
)

@router.post("/", response_model=schemas.UserReturn)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db), status_code=status.HTTP_201_CREATED):
  if db.query(models.User).filter(models.User.email == user.email).first():
    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")
  hashed_password = utils.hash_password(user.password)
  user.password = hashed_password

  new_user = models.User(**user.dict())
  db.add(new_user)
  db.commit() 
  db.refresh(new_user)
  return new_user

@router.get("/{id}", response_model=schemas.UserReturn)
def get_user(id: int, db: Session = Depends(get_db)):
  user = db.query(models.User).filter(models.User.id == id).first()
  if not user:
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"User with id {id} not found")
  return user
