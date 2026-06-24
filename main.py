from pydantic import BaseModel
from typing import Optional
from sqlmodel import SQLModel, create_engine, Session, Field, select
import bcrypt
from fastapi.middleware.cors import CORSMiddleware
import jwt
from datetime import datetime, timedelta

SECRET_KEY="your_secret_key"
ALGORITHM="HS256"

def create_access_token(data: dict):
    to_encode=data.copy()
    expire=datetime.utcnow()+timedelta(minutes=30)
    to_encode.update({"exp":expire})
    encoded_jwt=jwt.encode(to_encode,SECRET_KEY,algorithm=ALGORITHM)
    return encoded_jwt

DATABASE_URL="mysql+pymysql://root:060312@localhost:3306/practice_db"
engine=create_engine(DATABASE_URL)


class UserUpdate(BaseModel):
    username:str
    password:str
    age:int

class User(SQLModel,table=True):
    __tablename__="users"
    id: Optional[int]=Field(default=None,primary_key=True)
    username:str
    password:str
    age:int

SQLModel.metadata.create_all(engine)

from fastapi import FastAPI

app=FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"], 
    allow_headers=["*"],
)

@app.get("/")
def readroot():
    return {"message":"my first FastAPI"}

@app.post("/register")
def register(user:UserUpdate):
    with Session(engine) as session:
        password_byte=user.password.encode('utf-8')
        hashed=bcrypt.hashpw(password_byte,bcrypt.gensalt())
        user.password=hashed.decode('utf-8')
        db_user=User(
            username=user.username,
            password=user.password,
            age=user.age
        )
        session.add(db_user)
        session.commit()
        session.refresh(db_user)
        return{"msg":"注册成功","id":db_user.id}

@app.post("/login")
def login(user:User):
    with Session(engine) as session:
        #验证是否有用户名
        statement=select(User).where(User.username==user.username)
        db_user=session.exec(statement).first()
        if not db_user:
            return{"msg":"用户不存在"}
        
        #验证密码是否正确
        password_byte=user.password.encode('utf-8')
        db_passswordbyte=db_user.password.encode('utf-8')
        is_correct=bcrypt.checkpw(password_byte,db_passswordbyte)
        if not is_correct:
            return{"msg":"密码错误"}
        
        # 生成JWT令牌
        token=create_access_token(data={"user_id":db_user.id,"username":db_user.username,"Status":"Success"})


        return{"msg": "登录成功，欢迎回来","user_info": db_user.username,"access_token": token}
    

@app.get("/users")
def get_users():
    with Session(engine) as session:
        users=session.exec(select(User)).all()
        return users

@app.get("/users/{user_id}")
def get_user(user_id:int):
    with Session(engine) as session:
        user=session.get(User,user_id)
        if not user:
            return{"msg":"用户不存在"}
        return user

@app.put("/users/{user_id}")
def put_user(user_id:int,update_user:UserUpdate):
    with Session(engine) as session:
        db_user=session.get(User,user_id)
        if not db_user:
            return{"msg":"用户不存在 无法修改"}
        db_user.username=update_user.username
        db_user.password=update_user.password
        db_user.age=update_user.age
        session.add(db_user)
        session.commit()
        session.refresh(db_user)
        return {"msg":"修改成功"}

@app.delete("/users/{user_id}")
def deleter_user(user_id:int):
    with Session(engine) as session:
        user=session.get(User,user_id)
        if not user:
            return {"msg":"用户不存在 无法删除"}
        session.delete(user)
        session.commit()
        return{"msg":"修改成功"}