from fastapi import FastAPI, Response, status, HTTPException, Depends, APIRouter
from .. import schemas, utils, models
from ..database import get_db
from sqlalchemy.orm import Session
from typing import List
from .. import oath2
from typing import Optional
from sqlalchemy import func

router = APIRouter(
  prefix="/posts",
  tags=["Posts"]
)


@router.get("/", response_model=List[schemas.PostReturnWithVotes]) 
def get_posts(db: Session = Depends(get_db), limit: int = 10, skip: int = 0, search: Optional[str] = ""):
  results = db.query(models.Post, func.count(models.Vote.post_id).label("votes")).join(models.Vote, models.Vote.post_id == models.Post.id, isouter=True).group_by(models.Post.id).filter(models.Post.title.contains(search)).limit(limit).offset(skip).all()
  return results

@router.post("/", response_model=schemas.PostReturn)
def create_post(post: schemas.PostCreate, db: Session = Depends(get_db), user_id: int = Depends(oath2.get_current_user),  status_code = status.HTTP_201_CREATED):
  new_post = models.Post(owner_id=user_id.id, **post.dict())
  db.add(new_post)
  db.commit() 
  db.refresh(new_post)
  return new_post

@router.get("/{id}", response_model=schemas.PostReturnWithVotes) 
def get_post(id: int, db: Session = Depends(get_db)):
  post = db.query(models.Post, func.count(models.Vote.post_id).label("votes")).join(models.Vote, models.Vote.post_id == models.Post.id, isouter=True).group_by(models.Post.id).filter(models.Post.id == id).first()
  if not post:
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Post with id {id} not found")

  return post

@router.delete("/{id}")
def delete_post(id: int, db: Session = Depends(get_db), user_id: int = Depends(oath2.get_current_user), status_code=status.HTTP_204_NO_CONTENT):
  post = db.query(models.Post).filter(models.Post.id == id).first()
  if not post:
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Post with id {id} not found")
  if post.owner_id != user_id.id:
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to perform requested action")
  db.delete(post)
  db.commit()
  return {"message": f"Post with id {id} deleted"}

@router.put("/{id}", response_model=schemas.PostReturn)
def update_post(id: int, post: schemas.PostUpdate, db: Session = Depends(get_db), user_id: str = Depends(oath2.get_current_user)):
  stored_post = db.query(models.Post).filter(models.Post.id == id).first()
  if not stored_post:
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Post with id {id} not found")
  if stored_post.owner_id != user_id.id:
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to perform requested action")
  update_data = post.dict(exclude_unset=True)
  db.query(models.Post).filter(models.Post.id == id).update(update_data, synchronize_session='evaluate')
  db.commit()
  return stored_post