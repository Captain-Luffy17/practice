import os
from typing import Optional, List
from pydantic import BaseModel
from sqlmodel import SQLModel, create_engine, Session, Field, select
import bcrypt
from fastapi import FastAPI, Depends, HTTPException, status, Response, Request
from fastapi.middleware.cors import CORSMiddleware
import jwt
from datetime import datetime, timedelta
from dotenv import load_dotenv

# 加载 .env 文件中的环境变量
load_dotenv()

# 从环境变量中读取敏感信息，如果不存在则使用默认值，确保密码和密钥不泄露
SECRET_KEY = os.getenv("SECRET_KEY", "your_secret_key")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
DATABASE_URL = os.getenv("DATABASE_URL", "mysql+pymysql://root:060312@localhost:3306/practice_db")

engine = create_engine(DATABASE_URL)

# ====== 数据模型 (分离 DTO) ======

# 基础模型，包含共有的字段
class UserBase(SQLModel):
    username: str
    age: int

# 数据库模型，继承于基础模型，多了密码和主键ID
class User(UserBase, table=True):
    __tablename__ = "users"
    id: Optional[int] = Field(default=None, primary_key=True)
    password: str

# 注册时的请求模型：需要密码
class UserCreate(UserBase):
    password: str

# 修改用户信息时的请求模型：全部为可选
class UserUpdate(BaseModel):
    username: Optional[str] = None
    password: Optional[str] = None
    age: Optional[int] = None

# 返回给前端的数据模型（Data Transfer Object）：包含ID，但【绝对没有密码】
class UserOut(UserBase):
    id: int

class LoginRequest(BaseModel):
    username: str
    password: str

SQLModel.metadata.create_all(engine)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"], 
    allow_headers=["*"],
)

# ====== 依赖注入与鉴权拦截 ======

# 统一管理数据库连接的依赖注入
def get_session():
    with Session(engine) as session:
        yield session

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=30)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

# 依赖注入：检查 Token 是否有效（从 Cookie 读取）
def get_current_user(request: Request, session: Session = Depends(get_session)):
    token = request.cookies.get("access_token")
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="无法验证凭证或登录已过期"
    )
    if not token:
        raise credentials_exception
        
    try:
        # 解码检查 Token
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: int = payload.get("user_id")
        if user_id is None:
            raise credentials_exception
    except jwt.PyJWTError:
        raise credentials_exception
        
    # 查询用户是否存在
    user = session.get(User, user_id)
    if user is None:
        raise credentials_exception
    return user


# ====== API 路由 ======

@app.get("/")
def readroot():
    return {"message": "my first FastAPI"}

# response_model=UserOut 指定了返回值严格按照 UserOut 的格式过滤掉 password
@app.post("/register", response_model=UserOut)
def register(user: UserCreate, session: Session = Depends(get_session)):
    # 注册前先判断用户名有没有被占用
    statement = select(User).where(User.username == user.username)
    if session.exec(statement).first():
         raise HTTPException(status_code=400, detail="用户名已被占用")

    password_byte = user.password.encode('utf-8')
    hashed = bcrypt.hashpw(password_byte, bcrypt.gensalt())
    
    db_user = User(
        username=user.username,
        password=hashed.decode('utf-8'),
        age=user.age
    )
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user

@app.post("/login")
def login(user: LoginRequest, response: Response, session: Session = Depends(get_session)):
    statement = select(User).where(User.username == user.username)
    db_user = session.exec(statement).first()
    if not db_user:
        raise HTTPException(status_code=400, detail="用户不存在")
    
    password_byte = user.password.encode('utf-8')
    db_passwordbyte = db_user.password.encode('utf-8')
    is_correct = bcrypt.checkpw(password_byte, db_passwordbyte)
    if not is_correct:
         raise HTTPException(status_code=400, detail="密码错误")
    
    token = create_access_token(data={"user_id": db_user.id, "username": db_user.username})
    
    # 按照最严格的安全规范设置 HttpOnly, Secure 与 SameSite Cookie
    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,     # 禁止前端 JavaScript (document.cookie) 访问，防御 XSS 攻击
        secure=True,       # 仅在 HTTPS 以及 localhost 下传输，保护拦截
        samesite="lax",    # 允许部分跨站导航携带 Cookie，防御 CSRF 攻击，同时保持良好的用户体验
        max_age=1800       # 存活时间30分钟（1800秒）
    )
    return {"msg": "登录成功", "user_info": db_user.username}

@app.post("/logout")
def logout(response: Response):
    # 登出只需要让浏览器删除这个 cookie
    response.delete_cookie("access_token", httponly=True, secure=True, samesite="lax")
    return {"msg": "你已安全登出"}
    
# 增加 current_user = Depends(...) 强制要求提供有效 Token 才能调用此接口
@app.get("/users", response_model=List[UserOut])
def get_users(session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):
    users = session.exec(select(User)).all()
    return users

# 新增：直接获取当前登录用户的个人信息
@app.get("/users/me", response_model=UserOut)
def read_users_me(current_user: User = Depends(get_current_user)):
    return current_user

@app.get("/users/{user_id}", response_model=UserOut)
def get_user(user_id: int, session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):
    user = session.get(User, user_id)
    if not user:
         raise HTTPException(status_code=404, detail="用户不存在")
    return user

@app.put("/users/{user_id}", response_model=UserOut)
def put_user(user_id: int, update_user: UserUpdate, session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):
    db_user = session.get(User, user_id)
    if not db_user:
         raise HTTPException(status_code=404, detail="用户不存在")
    
    if update_user.username is not None:
        db_user.username = update_user.username
    if update_user.age is not None:
        db_user.age = update_user.age
    if update_user.password is not None:
        hashed = bcrypt.hashpw(update_user.password.encode('utf-8'), bcrypt.gensalt())
        db_user.password = hashed.decode('utf-8')
        
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user

@app.delete("/users/{user_id}")
def delete_user(user_id: int, session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):
    user = session.get(User, user_id)
    if not user:
         raise HTTPException(status_code=404, detail="用户不存在")
    session.delete(user)
    session.commit()
    return {"msg": "删除成功"}