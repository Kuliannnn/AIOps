---
name: generate-unit-tests
description: "为医保平台代码生成单元测试。当用户请求生成单元测试时触发。"
---

# 生成单元测试

## 任务描述
根据给定的代码或功能需求，自动生成完整的单元测试代码，覆盖各种场景和边界情况。

## 输入参数

| 参数名 | 类型 | 必需 | 说明 |
|--------|------|------|------|
| 代码文件路径 | 字符串 | 是 | 需要测试的代码文件 |
| 或功能描述 | 文本 | 是 | 如果没有代码，提供功能描述 |
| 测试框架 | 字符串 | 否 | Jest、Pytest、JUnit等 |

## 执行步骤

### 步骤 1：分析代码
- 识别函数/方法
- 分析输入输出
- 识别业务逻辑分支

### 步骤 2：设计测试用例
- 正常场景测试
- 边界值测试
- 异常场景测试
- Mock外部依赖

### 步骤 3：生成测试代码
- 使用合适的测试框架
- 添加测试描述
- 包含断言验证

## 输出格式

### 前端测试（Jest + React Testing Library）
```typescript
// ModelCard.test.tsx
import { render, screen, fireEvent } from '@testing-library/react';
import { ModelCard } from './ModelCard';

describe('ModelCard组件', () => {
  const mockModel = {
    id: 1,
    model_name: '测试模型',
    model_type: 2,
    created_at: '2024-01-01T10:00:00Z'
  };

  test('应该渲染模型名称', () => {
    render(<ModelCard model={mockModel} />);
    expect(screen.getByText('测试模型')).toBeInTheDocument();
  });

  test('点击删除按钮应该调用onDelete', () => {
    const onDelete = jest.fn();
    render(<ModelCard model={mockModel} onDelete={onDelete} />);

    const deleteButton = screen.getByRole('button', { name: /删除/ });
    fireEvent.click(deleteButton);

    expect(onDelete).toHaveBeenCalledWith(1);
  });

  test('加载状态时应该禁用按钮', () => {
    render(<ModelCard model={mockModel} loading={true} />);
    expect(screen.getByRole('button')).toBeDisabled();
  });
});
```

### 后端测试（Python Pytest）
```python
# test_model_service.py
import pytest
from app.services.model_service import ModelService
from app.models.model import Model

@pytest.fixture
def mock_db():
    """Mock数据库"""
    # 模拟数据库会话
    pass

def test_get_model_by_id(mock_db):
    """测试根据ID获取模型"""
    model = ModelService.get_by_id(1)
    assert model is not None
    assert model.id == 1
    assert model.model_name == "医保BERT模型"

def test_create_model_success(mock_db):
    """测试成功创建模型"""
    data = {
        "model_name": "新模型",
        "model_type": 2,
        "model_version": "v1.0.0"
    }
    model = ModelService.create(data)
    assert model.id is not None
    assert model.model_name == "新模型"

def test_create_model_duplicate_name(mock_db):
    """测试创建重名模型应该失败"""
    data = {
        "model_name": "已存在的模型",
        "model_type": 2
    }
    with pytest.raises(ValueError, match="模型名称已存在"):
        ModelService.create(data)

def test_get_model_list_with_pagination(mock_db):
    """测试分页查询"""
    result = ModelService.get_list(page=1, page_size=10)
    assert len(result.items) <= 10
    assert result.total >= 0
```

### API测试（Supertest）
```typescript
// models.api.test.ts
import request from 'supertest';
import app from '../app';

describe('模型管理API', () => {
  let authToken: string;

  beforeAll(async () => {
    // 登录获取token
    const response = await request(app)
      .post('/api/v1/auth/login')
      .send({ username: 'admin', password: '123456' });
    authToken = response.body.data.token;
  });

  describe('GET /api/v1/models', () => {
    test('应该返回模型列表', async () => {
      const response = await request(app)
        .get('/api/v1/models')
        .set('Authorization', `Bearer ${authToken}`)
        .expect(200);

      expect(response.body.code).toBe(200);
      expect(response.body.data.items).toBeInstanceOf(Array);
    });

    test('应该支持分页查询', async () => {
      const response = await request(app)
        .get('/api/v1/models?page=1&page_size=10')
        .set('Authorization', `Bearer ${authToken}`)
        .expect(200);

      expect(response.body.data.pagination.page).toBe(1);
      expect(response.body.data.pagination.page_size).toBe(10);
    });

    test('没有token应该返回401', async () => {
      await request(app)
        .get('/api/v1/models')
        .expect(401);
    });
  });

  describe('POST /api/v1/models', () => {
    test('应该成功创建模型', async () => {
      const newModel = {
        model_name: '测试模型',
        model_type: 2,
        model_version: 'v1.0.0'
      };

      const response = await request(app)
        .post('/api/v1/models')
        .set('Authorization', `Bearer ${authToken}`)
        .send(newModel)
        .expect(201);

      expect(response.body.data.model_name).toBe('测试模型');
      expect(response.body.data.id).toBeDefined();
    });

    test('缺少必填字段应该返回400', async () => {
      const invalidModel = {
        model_name: '测试模型'
        // 缺少 model_type 和 model_version
      };

      await request(app)
        .post('/api/v1/models')
        .set('Authorization', `Bearer ${authToken}`)
        .send(invalidModel)
        .expect(400);
    });
  });
});
```

## 测试覆盖场景

### 1. 正常场景测试
```typescript
test('正常流程应该成功', () => {
  // 测试正常业务流程
});
```

### 2. 边界值测试
```typescript
test('边界值：page_size最大100', () => {
  const result = validatePageSize(100);
  expect(result).toBe(100);
});

test('边界值：page_size超过100应该截断', () => {
  const result = validatePageSize(150);
  expect(result).toBe(100);
});
```

### 3. 异常场景测试
```typescript
test('空字符串应该抛出错误', () => {
  expect(() => validateName('')).toThrow('名称不能为空');
});

test('负数应该返回0', () => {
  expect(normalizeNumber(-1)).toBe(0);
});
```

### 4. Mock外部依赖
```typescript
test('应该成功调用API', async () => {
  // Mock axios
  jest.spyOn(api, 'get').mockResolvedValue({
    data: { id: 1, name: '测试' }
  });

  const result = await getModel(1);
  expect(result.name).toBe('测试');

  // 清理mock
  jest.restoreAllMocks();
});
```

## 使用示例

**用户输入：**
```
为 modelService.ts 生成单元测试
```

**或：**
```
为"创建模型"功能生成测试用例
```

**输出：**
- 完整的测试代码
- 多个测试用例（正常、异常、边界）
- Mock配置
- 测试数据

## 相关文档
- [测试规范](../docs/testing.md)
- [代码风格规范](../.claude/rules/code_style_rule.md)
