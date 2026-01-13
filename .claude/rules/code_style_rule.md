# 医保平台代码风格规范

## 🎯 规则目的
确保医保平台代码的一致性、可读性和可维护性。

## 📋 前端代码规范

### 1. TypeScript/JavaScript 规范

#### 1.1 命名规范

**变量命名（camelCase）：**
```typescript
// ✅ 正确
const userName = 'zhang_san';
const modelList = [];
const isLoggedIn = true;

// ❌ 错误
const username = 'zhang_san';
const ModelList = [];
const is_logged_in = true;
```

**常量命名（UPPER_SNAKE_CASE）：**
```typescript
// ✅ 正确
const MAX_MODEL_COUNT = 100;
const DEFAULT_PAGE_SIZE = 20;
const API_BASE_URL = 'https://api.example.com';

// ❌ 错误
const maxModelCount = 100;
const default_page_size = 20;
```

**函数命名（camelCase，动词开头）：**
```typescript
// ✅ 正确
function getUserInfo() {}
function createModel() {}
function handleSubmit() {}
function isLoading() {}

// ❌ 错误
function getuserinfo() {}
function Create_Model() {}
```

**类命名（PascalCase）：**
```typescript
// ✅ 正确
class UserModel {}
class TrainingService {}
class ApiService {}

// ❌ 错误
class userModel {}
class training_service {}
```

**接口/类型命名（PascalCase，I前缀可选）：**
```typescript
// ✅ 正确
interface UserInfo {}
interface ModelResponse {}
type ModelStatus = 1 | 2 | 3;

// ❌ 错误
interface userInfo {}
type model_status = 1 | 2 | 3;
```

#### 1.2 文件组织

**文件命名：**
- 组件文件：PascalCase（如：`ModelList.tsx`）
- 工具文件：camelCase（如：`apiHelper.ts`）
- 类型文件：camelCase.types.ts（如：`model.types.ts`）
- 常量文件：camelCase.constants.ts（如：`api.constants.ts`）

**目录结构：**
```
src/
├── components/          # 通用组件
│   ├── ModelCard.tsx
│   └── TrainingChart.tsx
├── pages/              # 页面组件
│   ├── ModelList/
│   │   ├── index.tsx
│   │   ├── service.ts
│   │   └── types.ts
│   └── Training/
├── services/           # API服务
│   ├── api.ts
│   └── modelService.ts
├── store/              # 状态管理
│   ├── index.ts
│   └── modules/
├── utils/              # 工具函数
│   ├── format.ts
│   └── validate.ts
├── hooks/              # 自定义Hook
│   ├── useModel.ts
│   └── useAuth.ts
└── types/              # 全局类型
    └── index.ts
```

#### 1.3 组件编写规范

**函数组件优先：**
```typescript
// ✅ 推荐：函数组件 + Hooks
interface ModelCardProps {
  model: Model;
  onDelete: (id: number) => void;
}

const ModelCard: React.FC<ModelCardProps> = ({ model, onDelete }) => {
  const [loading, setLoading] = useState(false);

  const handleDelete = async () => {
    setLoading(true);
    await onDelete(model.id);
    setLoading(false);
  };

  return (
    <div className="model-card">
      <h3>{model.name}</h3>
      <button onClick={handleDelete} disabled={loading}>
        {loading ? '删除中...' : '删除'}
      </button>
    </div>
  );
};
```

**组件 Props 类型定义：**
```typescript
// ✅ 正确：明确定义 Props 类型
interface ButtonProps {
  type?: 'primary' | 'secondary';
  size?: 'small' | 'medium' | 'large';
  onClick: () => void;
  children: React.ReactNode;
}

const Button: React.FC<ButtonProps> = ({
  type = 'primary',
  size = 'medium',
  onClick,
  children
}) => {
  return <button onClick={onClick}>{children}</button>;
};
```

**避免过多的嵌套：**
```typescript
// ❌ 避免：过多嵌套
<div>
  <div>
    <div>
      <span>内容</span>
    </div>
  </div>
</div>

// ✅ 推荐：提取子组件
const CardContent = () => <span>内容</span>;
const CardBody = () => <div><CardContent /></div>;
const Card = () => <div><CardBody /></div>;
```

#### 1.4 状态管理规范

**使用 Redux/Pinia 等状态管理库：**
```typescript
// store/modules/model.ts
interface ModelState {
  modelList: Model[];
  currentModel: Model | null;
  loading: boolean;
}

const initialState: ModelState = {
  modelList: [],
  currentModel: null,
  loading: false
};

// 使用 immer 处理不可变数据
const modelSlice = createSlice({
  name: 'model',
  initialState,
  reducers: {
    setModelList: (state, action) => {
      state.modelList = action.payload;
    },
    addModel: (state, action) => {
      state.modelList.push(action.payload);
    }
  }
});
```

**本地状态 vs 全局状态：**
- 仅在单个组件使用的状态：使用 `useState`
- 跨组件共享的状态：使用 Redux/Pinia
- 服务器缓存状态：使用 React Query/SWR

#### 1.5 API 调用规范

**使用统一的 API 服务：**
```typescript
// services/api.ts
import axios from 'axios';

const api = axios.create({
  baseURL: process.env.REACT_APP_API_URL,
  timeout: 10000
});

// 请求拦截器
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// 响应拦截器
api.interceptors.response.use(
  (response) => response.data,
  (error) => {
    if (error.response?.status === 401) {
      // 跳转到登录页
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export default api;
```

**API 函数封装：**
```typescript
// services/modelService.ts
import api from './api';

export const modelService = {
  // 获取模型列表
  getList: (params: ModelQueryParams) => {
    return api.get('/api/v1/models', { params });
  },

  // 获取模型详情
  getDetail: (id: number) => {
    return api.get(`/api/v1/models/${id}`);
  },

  // 创建模型
  create: (data: ModelCreateData) => {
    return api.post('/api/v1/models', data);
  },

  // 更新模型
  update: (id: number, data: ModelUpdateData) => {
    return api.put(`/api/v1/models/${id}`, data);
  },

  // 删除模型
  delete: (id: number) => {
    return api.delete(`/api/v1/models/${id}`);
  }
};
```

### 2. CSS/样式规范

**使用 CSS Modules 或 Tailwind CSS：**
```typescript
// ✅ 推荐：CSS Modules
import styles from './ModelCard.module.css';

const ModelCard = () => {
  return <div className={styles.card}>...</div>;
};

// ✅ 推荐：Tailwind CSS
const ModelCard = () => {
  return <div className="bg-white rounded-lg shadow-md p-4">...</div>;
};
```

**避免内联样式：**
```typescript
// ❌ 避免
<div style={{ color: 'red', fontSize: '16px' }}>...</div>

// ✅ 推荐
<div className="text-red-500 text-base">...</div>
```

## 📋 后端代码规范

### 1. Python (FastAPI/Django) 规范

#### 1.1 命名规范

```python
# ✅ 正确
class UserModel:
    pass

def get_user_info(user_id: int) -> dict:
    pass

MAX_MODEL_COUNT = 100
api_base_url = "https://api.example.com"

# ❌ 错误
class usermodel:
    pass

def GetUserInfo():
    pass
```

#### 1.2 文件组织

```
backend/
├── app/
│   ├── api/              # API路由
│   │   ├── v1/
│   │   │   ├── models.py
│   │   │   └── training.py
│   ├── models/           # 数据库模型
│   ├── schemas/          # Pydantic模型
│   ├── services/         # 业务逻辑
│   ├── core/             # 核心配置
│   └── utils/            # 工具函数
├── tests/                # 测试
└── requirements.txt
```

#### 1.3 类型注解

```python
# ✅ 正确：使用类型注解
from typing import List, Optional
from pydantic import BaseModel

class ModelCreate(BaseModel):
    name: str
    type: int
    description: Optional[str] = None

async def create_model(data: ModelCreate) -> Model:
    pass

# ❌ 错误：没有类型注解
async def create_model(data):
    pass
```

#### 1.4 异常处理

```python
# ✅ 正确：统一异常处理
from fastapi import HTTPException

async def get_model(model_id: int):
    model = await db.query(Model).filter(Model.id == model_id).first()
    if not model:
        raise HTTPException(status_code=404, detail="模型不存在")
    return model
```

### 2. Java (Spring Boot) 规范

#### 2.1 命名规范

```java
// ✅ 正确
public class UserModel {}

@RestController
public class ModelController {}

public interface ModelService {}

@Repository
public class ModelDao {}

// ❌ 错误
public class usermodel {}

public class modelController {}
```

#### 2.2 分层架构

```
src/main/java/com/medical/ai/
├── controller/      # 控制器层
├── service/         # 业务逻辑层
├── dao/             # 数据访问层
├── entity/          # 实体类
├── dto/             # 数据传输对象
├── config/          # 配置类
└── utils/           # 工具类
```

### 3. 通用规范

#### 3.1 注释规范

```typescript
/**
 * 获取模型列表
 * @param params 查询参数
 * @returns 模型列表
 */
async function getModelList(params: QueryParams): Promise<Model[]> {
  // 实现逻辑
}
```

#### 3.2 错误处理

```typescript
// ✅ 正确：捕获并处理异常
try {
  await createModel(data);
} catch (error) {
  console.error('创建模型失败:', error);
  message.error('创建失败，请重试');
}

// ❌ 错误：忽略异常
await createModel(data);
```

#### 3.3 代码格式化

**使用 ESLint + Prettier（前端）：**
```json
{
  "semi": true,
  "singleQuote": true,
  "tabWidth": 2,
  "trailingComma": "es5"
}
```

**使用 Black（Python）：**
```bash
pip install black
black .
```

**使用 Checkstyle（Java）：**

## ✅ 代码检查清单

提交代码前检查：

**前端：**
- [ ] 代码符合 ESLint 规范
- [ ] 组件有 TypeScript 类型定义
- [ ] 没有 console.log 调试代码
- [ ] 复杂逻辑有注释说明
- [ ] 组件职责单一，不超过300行

**后端：**
- [ ] 函数有类型注解
- [ ] 异常情况有处理
- [ ] 敏感信息已脱敏
- [ ] 日志记录适当
- [ ] 函数职责单一

**通用：**
- [ ] 变量命名语义化
- [ ] 没有硬编码的魔法值
- [ ] 没有重复代码（DRY原则）
- [ ] 函数不超过50行
- [ ] 嵌套不超过3层

## 🚫 禁止事项

- ❌ 禁止提交调试代码
- ❌ 禁止提交注释掉的代码
- ❌ 禁止使用拼音命名
- ❌ 禁止创建无用的变量和函数
- ❌ 禁止复制粘贴代码而不理解
- ❌ 禁止在生产环境打印敏感信息
- ❌ 禁止忽略类型检查
- ❌ 禁止提交格式化的代码
