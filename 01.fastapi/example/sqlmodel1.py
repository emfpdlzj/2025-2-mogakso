from sqlmodel import SQLModel, Field, Boolean
from typing import Optional
from datetime import datetime

class User(SQLModel, table=True):
  __tablename__ = "users"
  
  id : Optional[int] = Field(default=None, primary_key=True)
  username: str
  email:EmailStr = Field(max_length=128)
  is_host: bool = Field(default=false, sa_type=Boolean)