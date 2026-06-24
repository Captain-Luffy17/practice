# FastAPI + Vanilla JS 登录注册系统

这是一个基础的前后端分离的全栈 Web 应用程序示例。本次版本进行了**现代化的安全重构**，采用了基于 HttpOnly Cookie 的鉴权机制以及严格的 DTO (数据传输对象) 分离规范。后端使用 **FastAPI**，前端使用无框架的原生 **HTML/CSS/JS**。

## 🌟 核心特性与安全规范

- **高安全身份认证**：摒弃传统 LocalStorage 存储 Token 的方案，改为在后端动态生成 `HttpOnly, Secure, SameSite=Lax` 属性的 Cookie 验证机制，完美防御 XSS 跨站脚本攻击。
- **配置隔离设计**：所有数据库密码及 JWT 签发密钥全部抽离至 `.env` 环境变量文件，确保代码开源时不泄露敏感信息。
- **数据进出规范**：引入严格的数据传输对象 (DTO) 模型，对外接口强制通过 `response_model=UserOut` 过滤密码等私密字段。
- **优雅的依赖注入**：全局复用的数据库 Session 与自动化的鉴权拦截器。

## 🛠️ 技术栈

**后端 (Backend):**
- [FastAPI](https://fastapi.tiangolo.com/) - 快速的 Python 异步 Web 框架
- [SQLModel](https://sqlmodel.tiangolo.com/) - 结合 SQLAlchemy 的数据库操作
- `python-dotenv` - 环境变量读取
- `bcrypt` - 密码脱敏哈希加密
- `PyJWT` - JWT 令牌签发

**前端 (Frontend):**
- Native CSS3 / HTML5
- ES8 Async JavaScript (使用 Fetch 并在设置中启用 `credentials: "include"`)

**数据库 (Database):**
- MySQL

## 🚀 快速开始

### 1. 环境准备
确保你的电脑上已经安装 Python 与 MySQL 服务。在此数据库中新建名为 `practice_db` 的表：
```sql
CREATE DATABASE practice_db;
```

### 2. 配置与安装 (后端)
安装运行所需的依赖库:
```bash
pip install fastapi "uvicorn[standard]" sqlmodel bcrypt pyjwt pymysql python-dotenv
```

### 3. 配置环境变量
在项目根目录创建一个 `.env` 文件，并填入以下内容（根据你的实际情况修改用户名和密码）：
```env
DATABASE_URL=mysql+pymysql://root:123456@localhost:3306/practice_db
SECRET_KEY=填入你自己生成的一长串随机密钥
ALGORITHM=HS256
```

### 4. 运行服务
启动 FastAPI 后端服务：
```bash
uvicorn main:app --reload
```
服务默认运行在 `http://127.0.0.1:8000`。自动生成的接口文档可以通过访问 `http://127.0.0.1:8000/docs` 查看。

### 5. 前端运行
对于纯原生前端页面，只需通过双击在浏览器中打开，或者使用 VS Code 插件 `Live Server` 打开即可获得体验：
- 注册体验页：`test.html`
- 登录体验页：`login.html`

## 📂 项目结构

```text
practice/
├── main.py         # 包含安全重构的 FastAPI 后角逻辑
├── test.html       # 注册界面 UI
├── login.html      # 登录界面 UI
├── script.js       # 已适配 Cookie 自动凭证发送的 Fetch 请求
├── style.css       # 全局样式
├── .env            # 环境变量配置 (需要自己创建并不上传到 Git)
└── .gitignore      # Git忽略清单
```

## 📝 API 接口文档概览

- `POST /register`: 用户注册
- `POST /login`: 用户登录，并由后端种下安全的 Cookie 令牌
- `POST /logout`: 登出接口，请求摧毁登录对应的 Token Cookie
- `GET /users/me`: 读取已登录用户的个人信息 (需认证凭据)
- `GET /users`: 获取经过安全过滤的用户列表 (需认证凭据)
- `PUT /users/{id}`: 更新特定账户的信息 (需认证凭据)
- `DELETE /users/{id}`: 删除账户 (需认证凭据)
