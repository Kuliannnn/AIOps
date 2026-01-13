# 🚀 医保平台 - 快速开始指南

## 📋 前置要求

在开始之前，确保你的电脑上已安装：

### 必须安装的软件
- ✅ **Python 3.8+** - 后端开发
- ✅ **Node.js 16+** - 前端开发
- ✅ **MySQL 8.0+** - 数据库

### 检查是否已安装

```bash
# 检查 Python
python --version
# 或
python3 --version

# 检查 Node.js
node --version

# 检查 MySQL
mysql --version
```

**如果没有安装，请先安装这些软件！**

---

## 🗂️ 项目结构说明

```
医保平台/
├── database/migrations/        # 数据库SQL文件
│   ├── create_t_model_info.sql
│   ├── create_t_training_task.sql
│   ├── create_t_evaluation_task.sql
│   └── create_t_model_deployment.sql
│
├── backend/                     # 后端代码
│   └── app/
│       ├── models/              # 数据模型
│       ├── schemas/             # 数据验证
│       ├── services/            # 业务逻辑
│       └── api/v1/              # API接口
│
├── frontend/                    # 前端代码
│   └── src/
│       ├── types/               # 类型定义
│       ├── services/            # API调用
│       ├── pages/               # 页面组件
│       └── components/          # UI组件
│
└── docs/                        # 文档
    └── CLAUDE_GUIDE.md
```

---

## 🎯 使用方式

### 方式1：仅查看和学习代码（最简单）

如果你只是想**查看代码**，了解如何实现：

**你可以：**
1. ✅ 直接在IDE中查看所有文件
2. ✅ 阅读 SQL 文件了解数据库设计
3. ✅ 阅读 Python 文件了解后端逻辑
4. ✅ 阅读 TypeScript 文件了解前端代码

**不需要：**
- ❌ 安装任何依赖
- ❌ 运行任何服务
- ❌ 配置任何环境

---

### 方式2：搭建完整开发环境（推荐）

如果你想**真正运行**这个平台，按照以下步骤操作：

---

## 📝 完整部署步骤

### 第1步：创建数据库

```bash
# 1. 登录MySQL
mysql -u root -p

# 2. 创建数据库
CREATE DATABASE medical_ai CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

# 3. 退出MySQL
exit;
```

---

### 第2步：执行数据库迁移

```bash
# 进入项目目录
cd /Users/raochiyue/Documents/codes/internship/医保平台

# 按顺序执行SQL文件
mysql -u root -p medical_ai < database/migrations/create_t_model_info.sql
mysql -u root -p medical_ai < database/migrations/create_t_training_task.sql
mysql -u root -p medical_ai < database/migrations/create_t_evaluation_task.sql
mysql -u root -p medical_ai < database/migrations/create_t_model_deployment.sql

# 验证表是否创建成功
mysql -u root -p medical_ai -e "SHOW TABLES;"
```

**应该看到4个表：**
- t_model_info
- t_training_task
- t_evaluation_task
- t_model_deployment

---

### 第3步：配置后端

#### 3.1 创建配置文件

```bash
# 进入backend目录
cd backend

# 创建.env文件
cat > .env << 'EOF'
# 数据库配置
DATABASE_URL=mysql+pymysql://root:your_password@localhost:3306/medical_ai

# JWT密钥
SECRET_KEY=your-secret-key-here
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24

# API配置
API_HOST=0.0.0.0
API_PORT=8000
EOF
```

**注意：** 把 `your_password` 改成你的MySQL密码

#### 3.2 安装Python依赖

```bash
# 安装依赖
pip install fastapi uvicorn sqlalchemy pymysql pydantic python-jose[cryptography] passlib[bcrypt]

# 或者使用requirements.txt（如果有的话）
pip install -r requirements.txt
```

#### 3.3 测试后端

```bash
# 启动后端服务
uvicorn app.main:app --reload --port 8000

# 或者
python -m uvicorn app.main:app --reload --port 8000
```

**如果成功，你会看到：**
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

**测试API：**
```bash
# 访问API文档
open http://localhost:8000/docs

# 或在浏览器打开
# http://localhost:8000/docs
```

---

### 第4步：配置前端

#### 4.1 安装Node.js依赖

```bash
# 进入frontend目录
cd frontend

# 初始化项目（如果还没有）
npm init -y

# 安装React相关依赖
npm install react react-dom

# 安装TypeScript
npm install typescript @types/react @types/react-dom @types/node

# 安装UI框架
npm install antd @ant-design/icons

# 安装工具库
npm install axios

# 安装开发工具
npm install -D vite @vitejs/plugin-react
npm install -D eslint @typescript-eslint/parser @typescript-eslint/eslint-plugin
```

#### 4.2 创建配置文件

```bash
# 创建vite.config.ts
cat > vite.config.ts << 'EOF'
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      }
    }
  },
  resolve: {
    alias: {
      '@': '/src'
    }
  }
})
EOF

# 创建tsconfig.json
cat > tsconfig.json << 'EOF'
{
  "compilerOptions": {
    "target": "ES2020",
    "useDefineForClassFields": true,
    "lib": ["ES2020", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "skipLibCheck": true,
    "moduleResolution": "bundler",
    "allowImportingTsExtensions": true,
    "resolveJsonModule": true,
    "isolatedModules": true,
    "noEmit": true,
    "jsx": "react-jsx",
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noFallthroughCasesInSwitch": true,
    "baseUrl": ".",
    "paths": {
      "@/*": ["src/*"]
    }
  },
  "include": ["src"],
  "references": [{ "path": "./tsconfig.node.json" }]
}
EOF
```

#### 4.3 创建入口文件

```bash
# 创建index.html
cat > index.html << 'EOF'
<!DOCTYPE html>
<html lang="zh-CN">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>医保AI平台</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
EOF

# 创建src/main.tsx
mkdir -p src
cat > src/main.tsx << 'EOF'
import React from 'react'
import ReactDOM from 'react-dom/client'
import { ConfigProvider } from 'antd'
import zhCN from 'antd/locale/zh_CN'
import ModelPage from './pages/Model'

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <ConfigProvider locale={zhCN}>
      <ModelPage />
    </ConfigProvider>
  </React.StrictMode>,
)
EOF
```

#### 4.4 启动前端

```bash
# 启动前端开发服务器
npm run dev

# 或者
npx vite
```

**如果成功，你会看到：**
```
  ➜  Local:   http://localhost:3000/
  ➜  ready in 500ms
```

**访问应用：**
```bash
# 在浏览器打开
open http://localhost:3000
```

---

## 🎯 访问应用

### 后端API文档
```
http://localhost:8000/docs
```
这里有所有的API接口文档，可以直接测试！

### 前端应用
```
http://localhost:3000
```
模型管理页面

---

## ✅ 验证是否成功

### 1. 检查数据库
```bash
mysql -u root -p medical_ai -e "SELECT COUNT(*) FROM t_model_info;"
```

### 2. 测试后端API
```bash
# 获取模型列表
curl http://localhost:8000/api/v1/models

# 或者访问浏览器
# http://localhost:8000/docs
```

### 3. 访问前端
打开浏览器访问 `http://localhost:3000`

---

## 🐛 常见问题

### 问题1：MySQL连接失败
**错误：** `Can't connect to MySQL server`

**解决：**
```bash
# 检查MySQL是否运行
brew services list | grep mysql

# 启动MySQL
brew services start mysql

# 或
sudo systemctl start mysql
```

### 问题2：Python模块找不到
**错误：** `ModuleNotFoundError: No module named 'fastapi'`

**解决：**
```bash
pip install fastapi uvicorn sqlalchemy pydantic pymysql
```

### 问题3：前端红波浪线
**原因：** 没安装依赖

**解决：**
```bash
cd frontend
npm install
```

### 问题4：端口被占用
**错误：** `Address already in use`

**解决：**
```bash
# 查看占用端口的进程
lsof -i :8000

# 杀死进程
kill -9 <PID>

# 或使用其他端口
uvicorn app.main:app --port 8001
```

---

## 📖 学习路径

### 初学者（第1天）
1. ✅ 查看 SQL 文件，了解数据库设计
2. ✅ 查看 Model 文件，了解数据结构
3. ✅ 查看 Schema 文件，了解数据验证

### 进阶（第2-3天）
1. ✅ 查看 Service 文件，了解业务逻辑
2. ✅ 查看 API 文件，了解接口设计
3. ✅ 运行后端，测试API

### 高级（第4-5天）
1. ✅ 查看前端代码
2. ✅ 启动前端应用
3. ✅ 前后端联调

---

## 🎓 推荐学习顺序

### 1. 数据库设计（30分钟）
```
阅读文件：
1. database/migrations/create_t_model_info.sql
2. database/migrations/create_t_training_task.sql
3. database/migrations/create_t_evaluation_task.sql
4. database/migrations/create_t_model_deployment.sql
```

**学习要点：**
- 表名规范：`t_模块_功能`
- 字段类型选择
- 索引设计
- 外键关系

### 2. 后端数据模型（1小时）
```
阅读文件：
1. backend/app/models/model.py
2. backend/app/schemas/model.py
3. backend/app/services/model.py
4. backend/app/api/v1/models.py
```

**学习要点：**
- SQLAlchemy ORM
- Pydantic 数据验证
- FastAPI 路由设计
- 权限控制

### 3. 前端组件（1小时）
```
阅读文件：
1. frontend/src/types/model.ts
2. frontend/src/services/modelService.ts
3. frontend/src/pages/Model/index.tsx
4. frontend/src/components/ModelForm/index.tsx
```

**学习要点：**
- TypeScript 类型定义
- React Hooks
- Ant Design 组件
- API 调用

---

## 💡 提示

### 如果你是前端开发者
重点关注：
- ✅ 前端文件（.tsx, .ts）
- ✅ API 接口文档
- ✅ TypeScript 类型定义

### 如果你是后端开发者
重点关注：
- ✅ 后端文件（.py）
- ✅ 数据库设计（.sql）
- ✅ API 接口实现

### 如果你是全栈开发者
按顺序学习：
1. 数据库 → 后端Model → 后端Service → 后端API
2. 前端Types → 前端Service → 前端页面

---

## 🎉 总结

### 快速开始（3分钟）
```bash
# 1. 创建数据库
mysql -u root -p -e "CREATE DATABASE medical_ai;"

# 2. 执行SQL
mysql -u root -p medical_ai < database/migrations/create_t_model_info.sql

# 3. 查看代码（在IDE中打开）
# backend/app/models/model.py
# frontend/src/pages/Model/index.tsx
```

### 完整运行（30分钟）
```bash
# 1. 数据库迁移
# 2. 安装后端依赖并启动
# 3. 安装前端依赖并启动
# 4. 访问 http://localhost:3000
```

---

## 📞 需要帮助？

**遇到问题？**
1. 查看上面的"常见问题"部分
2. 检查日志信息
3. 确认所有依赖都已安装

**想了解更多？**
- 查看 [CLAUDE_GUIDE.md](../docs/CLAUDE_GUIDE.md)
- 查看 [FINAL_COMPLETE_REPORT.md](../FINAL_COMPLETE_REPORT.md)

---

**现在就开始吧！** 🚀✨
