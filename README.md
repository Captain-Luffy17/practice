# FastAPI + Vanilla JS 登录注册系统

这是一个基础的前后端分离的全栈 Web 应用程序示例。后端使用 **FastAPI** 构建了用户认证与增删改查（CRUD）接口，前端使用原生 **HTML/CSS/JS** 实现了简单的注册和登录界面。

## 🌟 功能特性

- **用户注册**：使用 `bcrypt` 对用户密码进行加密存储。
- **用户登录**：验证账号密码，并下发 `JWT (JSON Web Token)` 用于身份认证。
- **前后端分离**：前端使用 `Fetch API` 与后端的 RESTful API 进行数据交互，跨域问题（CORS）已在后端配置。
- **现代化页面设计**：提供了简洁的居中表单 UI 设计。
- **完整的 API 接口**：支持获取用户列表、查询单用户、修改用户信息及删除用户。

## 🛠️ 技术栈

**后端 (Backend):**
- [FastAPI](https://fastapi.tiangolo.com/) - 快速的 Python 异步 Web 框架
- [SQLModel](https://sqlmodel.tiangolo.com/) - 结合了 SQLAlchemy 和 Pydantic 的数据库交互库
- [PyMySQL](https://github.com/PyMySQL/PyMySQL) - Python 的 MySQL 驱动
- `bcrypt` - 密码哈希加密
- `PyJWT` - JWT 令牌生成与验证

**前端 (Frontend):**
- HTML5 / CSS3 (基于 Flexbox 的响应式布局)
- Vanilla JavaScript (原生 JS + Fetch API)

**数据库 (Database):**
- MySQL

## 🚀 快速开始

### 1. 环境准备
确保你的电脑上已安装：
- Python 3.8+
- MySQL 数据库服务

### 2. 创建数据库
在你的 MySQL 数据库中创建一个名为 `practice_db` 的数据库：
```sql
CREATE DATABASE practice_db;
```

### 3. 后端配置与运行
安装所需的 Python 依赖库（建议在虚拟环境中安装）：
```bash
pip install fastapi "uvicorn[standard]" sqlmodel bcrypt pyjwt pymysql
```

*(可选)* 如果你的 MySQL 用户名不是 `root` 或密码不是 `060312`，请在 `main.py` 中修改数据库连接字符串：
```python
DATABASE_URL="mysql+pymysql://用户名:密码@localhost:3306/practice_db"
```

启动后端服务器：
```bash
uvicorn main:app --reload
```
服务器启动后，API 将运行在 `http://127.0.0.1:8000`。你可以访问 `http://127.0.0.1:8000/docs` 查看自动生成的 Swagger UI 接口文档。

### 4. 前端运行
由于是原生前端项目，不需要编译打包：
1. 直接双击打开 `test.html` (注册页) 或 `login.html` (登录页)。
2. 或者使用 VS Code 的 `Live Server` 插件运行以获得更好的体验。

## 📂 项目结构

```text
practice/
├── main.py         # FastAPI 后端主程序代码
├── test.html       # 前端注册页面
├── login.html      # 前端登录页面
├── script.js       # 前端逻辑交互 (请求发送、DOM操作)
├── style.css       # 前端全局样式控制
└── .gitignore      # Git 忽略文件配置
```

## 📝 API 接口概览

- `POST /register`: 用户注册
- `POST /login`: 用户登录并返回 Token
- `GET /users`: 获取所有用户列表
- `GET /users/{user_id}`: 根据 ID 获取特定用户
- `PUT /users/{user_id}`: 修改用户信息
- `DELETE /users/{user_id}`: 删除用户
