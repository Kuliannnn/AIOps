---
name: create-module-prototype
description: "为医保平台模块创建完整的前端原型设计。当用户请求创建模块原型时触发。"
---

# 创建模块原型设计

## 任务描述
根据用户需求，为医保平台的某个模块创建完整的前端页面原型设计，包括页面结构、组件布局、交互设计等。

## 输入参数

| 参数名 | 类型 | 必需 | 说明 |
|--------|------|------|------|
| 模块名称 | 字符串 | 是 | 如：模型管理、训练任务、模型部署 |
| 功能列表 | 数组 | 是 | 该模块包含的功能点 |

## 执行步骤

### 步骤 1：分析模块需求
理解模块的业务场景和功能需求

### 步骤 2：设计页面结构
- 页面布局（侧边栏、顶部、内容区）
- 页面导航和路由
- 页面层级关系

### 步骤 3：设计组件
- 通用组件列表
- 业务组件设计
- 组件交互说明

### 步骤 4：生成原型图
- 页面线框图（使用Mermaid）
- 页面元素说明
- 交互流程图

## 输出格式

### 1. 页面结构图
```mermaid
graph TB
    Main[主页面] --> Sidebar[侧边栏]
    Main --> Header[顶部导航]
    Main --> Content[内容区]
    Content --> ModelList[模型列表页]
    Content --> ModelDetail[模型详情页]
    Content --> ModelCreate[创建模型页]
```

### 2. 页面布局说明
```markdown
## 模型管理模块 - 页面布局

### 顶部导航栏
- Logo + 系统名称
- 主导航菜单（模型、训练、部署、评测、监控）
- 用户信息 + 通知 + 设置

### 侧边栏
- 模型列表
- 训练任务
- 模型部署
- 数据集管理
- 评测任务

### 内容区
- 面包屑导航
- 操作按钮（新建、导入、导出）
- 数据表格/卡片
- 分页器
```

### 3. 组件清单
```markdown
## 核心组件

| 组件名 | 用途 | props |
|--------|------|-------|
| ModelCard | 模型卡片展示 | model, onEdit, onDelete |
| ModelTable | 模型列表表格 | data, columns, onSelectionChange |
| TrainingProgress | 训练进度条 | progress, status |
| GPUResource | GPU资源显示 | gpuInfo |
```

### 4. 交互流程
```mermaid
sequenceDiagram
    participant User as 用户
    participant UI as 前端界面
    participant API as 后端API

    User->>UI: 点击"创建模型"按钮
    UI->>UI: 打开对话框
    User->>UI: 填写表单
    User->>UI: 点击"提交"
    UI->>API: POST /api/v1/models
    API-->>UI: 返回创建结果
    UI-->>User: 显示成功提示
    UI->>UI: 刷新列表
```

### 5. 页面元素清单
```markdown
## 模型列表页

### 操作区
- 新建模型按钮
- 批量导入按钮
- 搜索框
- 筛选下拉框（模型类型、状态）

### 列表区
- 表格组件
  - 列：模型名称、类型、版本、创建时间、创建人、状态、操作
  - 复选框（批量选择）
  - 操作按钮：查看、编辑、删除、部署、训练

### 分页区
- 页码跳转
- 每页数量选择
- 总数显示
```

## 使用示例

**用户输入：**
```
为模型部署模块创建原型设计，包括部署列表、创建部署、部署详情等页面
```

**输出：**
- 完整的页面结构图
- 每个页面的布局说明
- 组件清单和设计
- 交互流程图

## 相关文档
- [UI/UX设计文档](../docs/ui-design.md)
- [前端开发规范](../.claude/rules/code_style_rule.md)
