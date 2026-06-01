from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

class PostCreate(BaseModel):
  title: str
  content: str
  published: bool = True

class PostUpdate(PostCreate):
  title: Optional[str] = None
  content: Optional[str] = None
  published: Optional[bool] = None


class UserReturn(BaseModel):
  id: int
  email: EmailStr
  created_at: datetime

  class Config:
    orm_mode = True
    
class PostReturn(PostCreate):
  id: int
  created_at: datetime
  owner_id: int
  owner: UserReturn

  class Config:
    orm_mode = True
  
class PostReturnWithVotes(BaseModel):
  Post: PostReturn
  votes: int

  class Config:
    orm_mode = True
  
class UserCreate(BaseModel):
  email: EmailStr
  password: str


class UserLogin(BaseModel):
  email: EmailStr
  password: str

class Token(BaseModel):
  access_token: str
  token_type: str

class TokenData(BaseModel):
  user_id: Optional[int] = None

class Vote(BaseModel):
  post_id: int
  dir: int