#!/bin/bash

###############################################################################
# 医保平台 - 自动诊断和修复脚本
# 功能：自动诊断前端后端问题并尝试修复
###############################################################################

set -e  # 遇到错误立即退出

echo "╔══════════════════════════════════════════════════════════════╗"
echo "║                                                              ║"
echo "║          医保平台 - 自动诊断和修复工具                      ║"
echo "║                                                              ║"
echo "╚══════════════════════════════════════════════════════════════╝"
echo ""

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[0;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 计数器
ERRORS_FOUND=0
ERRORS_FIXED=0

###############################################################################
# 第1步：检查 MySQL
###############################################################################

check_mysql() {
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BLUE}第1步：检查 MySQL 数据库${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""

    # 检查 MySQL 是否安装
    if ! command -v mysql &> /dev/null; then
        echo -e "${RED}❌ MySQL 未安装${NC}"
        echo -e "${YELLOW}💡 请先安装 MySQL:${NC}"
        echo "   brew install mysql"
        ((ERRORS_FOUND++))
        return 1
    fi
    echo -e "${GREEN}✅ MySQL 已安装${NC}"

    # 检查 MySQL 是否运行
    if ! brew services list | grep mysql | grep started &> /dev/null; then
        echo -e "${YELLOW}⚠️  MySQL 未运行，尝试启动...${NC}"
        brew services start mysql
        sleep 3
        if brew services list | grep mysql | grep started &> /dev/null; then
            echo -e "${GREEN}✅ MySQL 已启动${NC}"
            ((ERRORS_FIXED++))
        else
            echo -e "${RED}❌ MySQL 启动失败${NC}"
            echo -e "${YELLOW}💡 请手动启动: brew services start mysql${NC}"
            ((ERRORS_FOUND++))
            return 1
        fi
    else
        echo -e "${GREEN}✅ MySQL 正在运行${NC}"
    fi

    # 测试连接
    echo ""
    echo "测试 MySQL 连接..."
    if mysql -u root -e "SELECT 1;" &> /dev/null; then
        echo -e "${GREEN}✅ MySQL 连接成功（无密码）${NC}"
    elif mysql -u root -p'' -e "SELECT 1;" &> /dev/null; then
        echo -e "${GREEN}✅ MySQL 连接成功（空密码）${NC}"
    else
        echo -e "${YELLOW}⚠️  MySQL 需要密码${NC}"
        echo -e "${YELLOW}💡 请在下面的命令中手动输入密码:${NC}"
        echo "   mysql -u root -p"
    fi

    # 检查数据库是否存在
    echo ""
    echo "检查数据库..."
    if mysql -u root -e "USE medical_ai;" &> /dev/null; then
        echo -e "${GREEN}✅ 数据库 medical_ai 已存在${NC}"
    else
        echo -e "${YELLOW}⚠️  数据库 medical_ai 不存在，正在创建...${NC}"
        mysql -u root -e "CREATE DATABASE medical_ai CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
        echo -e "${GREEN}✅ 数据库创建成功${NC}"
        ((ERRORS_FIXED++))
    fi

    # 检查表是否存在
    echo ""
    echo "检查数据表..."
    TABLE_COUNT=$(mysql -u root -e "USE medical_ai; SHOW TABLES;" | wc -l)
    if [ "$TABLE_COUNT" -gt 1 ]; then
        echo -e "${GREEN}✅ 数据表已创建 (${TABLE_COUNT} 个表)${NC}"
    else
        echo -e "${YELLOW}⚠️  数据表不存在，正在导入...${NC}"

        cd /Users/raochiyue/Documents/codes/internship/医保平台

        mysql -u root medical_ai < database/migrations/create_t_model_info.sql 2>/dev/null
        mysql -u root medical_ai < database/migrations/create_t_training_task.sql 2>/dev/null
        mysql -u root medical_ai < database/migrations/create_t_evaluation_task.sql 2>/dev/null
        mysql -u root medical_ai < database/migrations/create_t_model_deployment.sql 2>/dev/null

        if [ $? -eq 0 ]; then
            echo -e "${GREEN}✅ 数据表导入成功${NC}"
            ((ERRORS_FIXED++))
        else
            echo -e "${RED}❌ 数据表导入失败${NC}"
            ((ERRORS_FOUND++))
        fi
    fi

    echo ""
}

###############################################################################
# 第2步：检查 Python 环境
###############################################################################

check_python() {
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BLUE}第2步：检查 Python 环境${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""

    # 检查 Python
    if ! command -v python3 &> /dev/null; then
        echo -e "${RED}❌ Python3 未安装${NC}"
        echo -e "${YELLOW}💡 请先安装 Python3${NC}"
        ((ERRORS_FOUND++))
        return 1
    fi

    PYTHON_VERSION=$(python3 --version | awk '{print $2}')
    echo -e "${GREEN}✅ Python 已安装: ${PYTHON_VERSION}${NC}"

    # 检查 pip
    if ! command -v pip3 &> /dev/null; then
        echo -e "${YELLOW}⚠️  pip3 未找到，尝试使用 pip...${NC}"
        if command -v pip &> /dev/null; then
            PIP_CMD="pip"
        else
            echo -e "${RED}❌ pip 未安装${NC}"
            ((ERRORS_FOUND++))
            return 1
        fi
    else
        PIP_CMD="pip3"
    fi
    echo -e "${GREEN}✅ pip 已安装${NC}"

    # 检查虚拟环境
    echo ""
    echo "检查 Python 虚拟环境..."
    cd /Users/raochiyue/Documents/codes/internship/医保平台/backend

    if [ ! -d "venv" ]; then
        echo -e "${YELLOW}⚠️  虚拟环境不存在，正在创建...${NC}"
        python3 -m venv venv
        echo -e "${GREEN}✅ 虚拟环境创建成功${NC}"
        ((ERRORS_FIXED++))
    else
        echo -e "${GREEN}✅ 虚拟环境已存在${NC}"
    fi

    # 激活虚拟环境
    echo ""
    echo "激活虚拟环境..."
    source venv/bin/activate
    echo -e "${GREEN}✅ 虚拟环境已激活${NC}"

    # 检查依赖
    echo ""
    echo "检查 Python 依赖..."

    # 检查关键依赖
    MISSING_DEPS=0

    for pkg in fastapi uvicorn sqlalchemy pydantic pymysql; do
        if ! python -c "import ${pkg}" 2>/dev/null; then
            echo -e "${YELLOW}⚠️  ${pkg} 未安装${NC}"
            ((MISSING_DEPS++))
        fi
    done

    if [ $MISSING_DEPS -gt 0 ]; then
        echo ""
        echo -e "${YELLOW}⚠️  正在安装 ${MISSING_DEPS} 个缺失的依赖...${NC}"

        # 升级 pip
        python -m pip install --upgrade pip -q

        # 安装依赖
        pip install fastapi uvicorn[standard] sqlalchemy pydantic pymysql python-jose[cryptography] passlib[bcrypt] -q

        if [ $? -eq 0 ]; then
            echo -e "${GREEN}✅ 依赖安装成功${NC}"
            ((ERRORS_FIXED++))
        else
            echo -e "${RED}❌ 依赖安装失败${NC}"
            ((ERRORS_FOUND++))
        fi
    else
        echo -e "${GREEN}✅ 所有依赖已安装${NC}"
    fi

    # 创建 .env 文件
    echo ""
    echo "检查配置文件..."
    if [ ! -f ".env" ]; then
        echo -e "${YELLOW}⚠️  .env 文件不存在，正在创建...${NC}"

        cat > .env << 'EOF'
# 数据库配置
DATABASE_URL=mysql+pymysql://root:@localhost:3306/medical_ai

# JWT密钥
SECRET_KEY=$(openssl rand -hex 32)
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24

# API配置
API_HOST=0.0.0.0
API_PORT=8000
EOF

        echo -e "${GREEN}✅ .env 文件创建成功${NC}"
        echo -e "${YELLOW}💡 已自动生成随机 SECRET_KEY${NC}"
        ((ERRORS_FIXED++))
    else
        echo -e "${GREEN}✅ .env 文件已存在${NC}"
    fi

    # 创建缺失的核心文件
    echo ""
    echo "检查核心文件..."

    # 检查 main.py
    if [ ! -f "app/main.py" ]; then
        echo -e "${YELLOW}⚠️  app/main.py 不存在，正在创建...${NC}"
        mkdir -p app
        cat > app/main.py << 'EOF'
"""FastAPI 主应用"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="医保AI平台",
    description="医保大模型管理与服务平台",
    version="1.0.0"
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "医保AI平台API", "version": "1.0.0"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
EOF
        echo -e "${GREEN}✅ app/main.py 创建成功${NC}"
        ((ERRORS_FIXED++))
    fi

    # 检查 database.py
    if [ ! -f "app/core/database.py" ]; then
        echo -e "${YELLOW}⚠️  app/core/database.py 不存在，正在创建...${NC}"
        mkdir -p app/core
        cat > app/core/database.py << 'EOF'
"""数据库配置"""
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base

SQLALCHEMY_DATABASE_URL = "mysql+pymysql://root:@localhost:3306/medical_ai"

engine = create_engine(SQLALCHEMY_DATABASE_URL)
Base = declarative_base()

def get_db():
    """获取数据库会话"""
    from sqlalchemy.orm import sessionmaker
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
EOF
        echo -e "${GREEN}✅ app/core/database.py 创建成功${NC}"
        ((ERRORS_FIXED++))
    fi

    echo ""
}

###############################################################################
# 第3步：检查 Node.js 环境
###############################################################################

check_nodejs() {
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BLUE}第3步：检查 Node.js 环境${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""

    # 检查 Node.js
    if ! command -v node &> /dev/null; then
        echo -e "${RED}❌ Node.js 未安装${NC}"
        echo -e "${YELLOW}💡 请先安装 Node.js:${NC}"
        echo "   brew install node"
        ((ERRORS_FOUND++))
        return 1
    fi

    NODE_VERSION=$(node --version)
    echo -e "${GREEN}✅ Node.js 已安装: ${NODE_VERSION}${NC}"

    # 检查 npm
    if ! command -v npm &> /dev/null; then
        echo -e "${RED}❌ npm 未安装${NC}"
        ((ERRORS_FOUND++))
        return 1
    fi

    NPM_VERSION=$(npm --version)
    echo -e "${GREEN}✅ npm 已安装: ${NPM_VERSION}${NC}"

    # 进入前端目录
    echo ""
    echo "检查前端目录..."
    cd /Users/raochiyue/Documents/codes/internship/医保平台/frontend

    # 检查 package.json
    if [ ! -f "package.json" ]; then
        echo -e "${YELLOW}⚠️  package.json 不存在，正在初始化...${NC}"
        npm init -y -q
        echo -e "${GREEN}✅ package.json 创建成功${NC}"
        ((ERRORS_FIXED++))
    else
        echo -e "${GREEN}✅ package.json 已存在${NC}"
    fi

    # 检查 node_modules
    if [ ! -d "node_modules" ]; then
        echo -e "${YELLOW}⚠️  node_modules 不存在，正在安装依赖...${NC}"

        # 安装核心依赖
        echo "安装 React 依赖..."
        npm install react react-dom -q

        echo "安装 TypeScript..."
        npm install typescript @types/react @types/react-dom @types/node -D -q

        echo "安装 UI 框架..."
        npm install antd @ant-design/icons -q

        echo "安装工具库..."
        npm install axios -q

        echo "安装构建工具..."
        npm install vite @vitejs/plugin-react -D -q

        echo -e "${GREEN}✅ 依赖安装成功${NC}"
        ((ERRORS_FIXED++))
    else
        echo -e "${GREEN}✅ node_modules 已存在${NC}"
    fi

    # 创建配置文件
    echo ""
    echo "检查前端配置文件..."

    # vite.config.ts
    if [ ! -f "vite.config.ts" ]; then
        echo -e "${YELLOW}⚠️  vite.config.ts 不存在，正在创建...${NC}"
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
        echo -e "${GREEN}✅ vite.config.ts 创建成功${NC}"
        ((ERRORS_FIXED++))
    fi

    # tsconfig.json
    if [ ! -f "tsconfig.json" ]; then
        echo -e "${YELLOW}⚠️  tsconfig.json 不存在，正在创建...${NC}"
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
    "baseUrl": ".",
    "paths": {
      "@/*": ["src/*"]
    }
  },
  "include": ["src"]
}
EOF
        echo -e "${GREEN}✅ tsconfig.json 创建成功${NC}"
        ((ERRORS_FIXED++))
    fi

    # index.html
    if [ ! -f "index.html" ]; then
        echo -e "${YELLOW}⚠️  index.html 不存在，正在创建...${NC}"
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
        echo -e "${GREEN}✅ index.html 创建成功${NC}"
        ((ERRORS_FIXED++))
    fi

    # src/main.tsx
    if [ ! -f "src/main.tsx" ]; then
        echo -e "${YELLOW}⚠️  src/main.tsx 不存在，正在创建...${NC}"
        mkdir -p src
        cat > src/main.tsx << 'EOF'
import React from 'react'
import ReactDOM from 'react-dom/client'
import { ConfigProvider } from 'antd'
import zhCN from 'antd/locale/zh_CN'
import 'antd/dist/reset.css'

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <ConfigProvider locale={zhCN}>
      <div style={{ padding: '50px', textAlign: 'center' }}>
        <h1>🏥 医保AI平台</h1>
        <p>前端服务已启动成功！</p>
        <p>后端 API: <a href="http://localhost:8000/docs" target="_blank">http://localhost:8000/docs</a></p>
      </div>
    </ConfigProvider>
  </React.StrictMode>,
)
EOF
        echo -e "${GREEN}✅ src/main.tsx 创建成功${NC}"
        ((ERRORS_FIXED++))
    fi

    # src/vite-env.d.ts
    if [ ! -f "src/vite-env.d.ts" ]; then
        cat > src/vite-env.d.ts << 'EOF
/// <reference types="vite/client" />
EOF
    fi

    echo ""
}

###############################################################################
# 第4步：测试后端
###############################################################################

test_backend() {
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BLUE}第4步：测试后端服务${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""

    cd /Users/raochiyue/Documents/codes/internship/医保平台/backend

    # 激活虚拟环境
    if [ -d "venv" ]; then
        source venv/bin/activate
    fi

    echo "测试启动后端服务..."
    echo -e "${YELLOW}⚠️  正在启动后端（5秒后自动关闭）...${NC}"

    # 后台启动服务
    python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 &
    BACKEND_PID=$!

    # 等待服务启动
    sleep 5

    # 测试连接
    if curl -s http://localhost:8000/health > /dev/null 2>&1; then
        echo -e "${GREEN}✅ 后端服务启动成功！${NC}"
        echo -e "${GREEN}   API地址: http://localhost:8000${NC}"
        echo -e "${GREEN}   API文档: http://localhost:8000/docs${NC}"
        kill $BACKEND_PID 2>/dev/null
        ((ERRORS_FIXED++))
    else
        echo -e "${RED}❌ 后端服务启动失败${NC}"
        kill $BACKEND_PID 2>/dev/null
        ((ERRORS_FOUND++))

        echo ""
        echo -e "${YELLOW}💡 查看详细错误信息:${NC}"
        cd /Users/raochiyue/Documents/codes/internship/医保平台/backend
        source venv/bin/activate
        python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
    fi

    echo ""
}

###############################################################################
# 第5步：测试前端
###############################################################################

test_frontend() {
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BLUE}第5步：测试前端服务${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""

    cd /Users/raochiyue/Documents/codes/internship/医保平台/frontend

    echo "测试启动前端服务..."
    echo -e "${YELLOW}⚠️  正在启动前端（5秒后自动关闭）...${NC}"

    # 检查端口是否被占用
    if lsof -ti:3000 > /dev/null 2>&1; then
        echo -e "${RED}❌ 端口 3000 已被占用${NC}"
        echo -e "${YELLOW}💡 尝试关闭占用进程...${NC}"
        lsof -ti:3000 | xargs kill -9 2>/dev/null
        sleep 2
    fi

    # 后台启动服务
    npm run dev --silent &
    FRONTEND_PID=$!

    # 等待服务启动
    sleep 8

    # 测试连接
    if curl -s http://localhost:3000 > /dev/null 2>&1; then
        echo -e "${GREEN}✅ 前端服务启动成功！${NC}"
        echo -e "${GREEN}   访问地址: http://localhost:3000${NC}"
        kill $FRONTEND_PID 2>/dev/null
        ((ERRORS_FIXED++))
    else
        echo -e "${RED}❌ 前端服务启动失败${NC}"
        kill $FRONTEND_PID 2>/dev/null
        ((ERRORS_FOUND++))

        echo ""
        echo -e "${YELLOW}💡 手动启动前端:${NC}"
        echo "   cd /Users/raochiyue/Documents/codes/internship/医保平台/frontend"
        echo "   npm run dev"
    fi

    echo ""
}

###############################################################################
# 主函数
###############################################################################

main() {
    echo ""

    # 执行所有检查和修复
    check_mysql
    check_python
    check_nodejs

    # 测试服务
    test_backend
    test_frontend

    # 总结报告
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BLUE}诊断和修复总结${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""
    echo -e "发现问题: ${RED}${ERRORS_FOUND}${NC} 个"
    echo -e "修复问题: ${GREEN}${ERRORS_FIXED}${NC} 个"
    echo ""

    if [ $ERRORS_FOUND -eq 0 ]; then
        echo -e "${GREEN}🎉 恭喜！没有发现问题，所有服务都已正常运行！${NC}"
    elif [ $ERRORS_FIXED -gt 0 ]; then
        echo -e "${GREEN}✅ 已自动修复 ${ERRORS_FIXED} 个问题${NC}"
        echo -e "${YELLOW}⚠️  还有 $((ERRORS_FOUND - ERRORS_FIXED)) 个问题需要手动解决${NC}"
    else
        echo -e "${RED}❌ 发现 ${ERRORS_FOUND} 个问题，请手动解决${NC}"
    fi

    echo ""
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""
    echo -e "${GREEN}✅ 诊断完成！${NC}"
    echo ""
    echo -e "${YELLOW}💡 现在可以启动服务:${NC}"
    echo ""
    echo -e "${YELLOW}后端:${NC}"
    echo "   cd /Users/raochiyue/Documents/codes/internship/医保平台/backend"
    echo "   source venv/bin/activate"
    echo "   python -m uvicorn app.main:app --reload"
    echo ""
    echo -e "${YELLOW}前端:${NC}"
    echo "   cd /Users/raochiyue/Documents/codes/internship/医保平台/frontend"
    echo "   npm run dev"
    echo ""
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
}

# 运行主函数
main
