# 📁 医保平台文件组织规范

## 📋 目录结构概览

```
医保平台/
├── 📂 backend/                    # 后端服务
├── 📂 frontend/                   # 前端应用
├── 📂 docs/                       # 📚 所有文档（集中管理）
│   ├── 📂 getting-started/        # 快速开始
│   ├── 📂 user-guides/            # 用户指南
│   ├── 📂 development/            # 开发文档
│   ├── 📂 architecture/           # 架构设计
│   ├── 📂 api/                    # API文档
│   ├── 📂 testing/                # 测试报告
│   ├── 📂 product/                # 产品文档
│   └── 📂 ui/                     # UI/UX文档
├── 📂 scripts/                    # 脚本工具
├── 📂 skills/                     # Claude AI 技能
├── 📂 database/                   # 数据库相关
├── 📂 logs/                       # 日志文件
├── 📂 product/                    # 产品文档（待迁移到 docs/product/）
├── 📂 .claude/                    # Claude 配置
├── 📄 .gitignore                  # Git 忽略规则
├── 📄 README.md                   # 项目主页
└── 📄 SETUP.md                    # 安装指南
```

---

## 📚 文档目录结构（docs/）

### 1️⃣ getting-started/ - 快速开始
```
docs/getting-started/
├── SETUP.md                       # 完整安装指南
├── QUICK_REFERENCE.md             # 快速参考
└── SUPPORTED_FORMATS.md           # 支持的格式
```

### 2️⃣ user-guides/ - 用户指南
```
docs/user-guides/
├── 真实训练准备指南.md
├── REAL_EVALUATION_GUIDE.md       # 真实评估指南
├── 训练功能使用指南.md
└── 训练脚本上传指南.md
```

### 3️⃣ development/ - 开发文档
```
docs/development/
├── Keras和Parquet支持更新.md
├── 项目结构说明.md
└── 代码规范.md
```

### 4️⃣ architecture/ - 架构设计
```
docs/architecture/
├── 系统架构设计.md
├── 数据库设计.md
└── 技术栈说明.md
```

### 5️⃣ api/ - API文档
```
docs/api/
├── API设计规范.md
├── 接口清单.md
└── 错误码说明.md
```

### 6️⃣ testing/ - 测试报告
```
docs/testing/
├── QUEUE_SYSTEM_TEST_REPORT.md
├── QUEUE_EXECUTOR_TEST_REPORT.md
└── CLEANUP_REPORT.md
```

### 7️⃣ product/ - 产品文档
```
docs/product/
├── prd/                           # 产品需求文档
├── brd/                           # 业务需求文档
├── srs/                           # 软件需求规格
├── acceptance/                    # 验收标准
├── api-dict/                      # API字典
├── versions/                      # 版本记录
└── prototype/                     # 原型设计
```

### 8️⃣ ui/ - UI/UX文档
```
docs/ui/
├── UI主题设计说明.md
├── 深色模式使用说明.md
└── 深色模式增强说明.md
```

---

## 🔄 文件迁移计划

### 需要移动的文件

| 当前位置 | 目标位置 | 文件 |
|---------|---------|------|
| `/` | `docs/getting-started/` | SETUP.md |
| `/` | `docs/getting-started/` | QUICK_REFERENCE.md |
| `/` | `docs/getting-started/` | SUPPORTED_FORMATS.md |
| `/` | `docs/user-guides/` | 真实训练准备指南.md |
| `/` | `docs/user-guides/` | REAL_EVALUATION_GUIDE.md |
| `/` | `docs/testing/` | QUEUE_SYSTEM_TEST_REPORT.md |
| `/` | `docs/testing/` | QUEUE_EXECUTOR_TEST_REPORT.md |
| `/` | `docs/testing/` | CLEANUP_REPORT.md |
| `/` | `docs/ui/` | UI主题设计说明.md |
| `/` | `docs/ui/` | 深色模式使用说明.md |
| `/` | `docs/ui/` | 深色模式增强说明.md |
| `/` | ❌ 删除 | FILE_ORGANIZATION_REPORT.md (重复) |
| `docs/guides/` | `docs/user-guides/` | 所有指南文档 |
| `docs/guidelines/` | `docs/development/` | 所有规范文档 |
| `docs/reports/` | `docs/testing/` | 所有报告文档 |
| `product/` | `docs/product/` | 所有产品文档 |

---

## 📝 根目录保留文件

根目录只保留以下文件：

```
医保平台/
├── README.md                      # ✅ 项目主页（必须）
├── SETUP.md                       # ✅ 快速安装（保留，或移到 docs/）
├── .gitignore                     # ✅ Git配置
├── LICENSE                        # ✅ 许可证
└── CHANGELOG.md                   # ✅ 变更日志（建议添加）
```

---

## 🗂️ 文件命名规范

### Markdown 文档
- 使用中文：清晰、直观
- 使用英文：技术文档、API文档
- 示例：
  - ✅ `快速开始指南.md`
  - ✅ `API设计规范.md`
  - ❌ `快速开始.md` (不够具体)
  - ❌ `doc1.md` (无意义)

### 代码文件
- 使用英文，遵循各语言规范
- 示例：
  - ✅ `modelService.ts`
  - ✅ `train_model.py`
  - ❌ `模型服务.ts`

### 测试文件
- 格式：`{模块名}.test.{扩展名}`
- 示例：
  - ✅ `modelService.test.ts`
  - ✅ `api.test.py`

---

## 📋 各目录职责说明

### 📂 backend/ - 后端服务
```
backend/
├── app/                           # 应用代码
│   ├── api/                       # API 路由
│   ├── core/                      # 核心功能
│   ├── models/                    # 数据模型
│   ├── services/                  # 业务逻辑
│   └── utils/                     # 工具函数
├── scripts/                       # 📜 工具脚本
│   └── download_models.py         # 模型下载脚本
├── tests/                         # 🧪 测试代码
├── uploads/                       # 📤 上传文件（已忽略）
├── logs/                          # 📋 日志文件
├── metrics/                       # 📊 指标数据
├── migrations/                    # 数据库迁移
├── notebooks/                     # Jupyter 笔记本
└── requirements.txt               # Python 依赖
```

### 📂 frontend/ - 前端应用
```
frontend/
├── src/
│   ├── components/                # React 组件
│   ├── pages/                     # 页面组件
│   ├── services/                  # API 服务
│   ├── styles/                    # 样式文件
│   ├── contexts/                  # React Context
│   ├── hooks/                     # 自定义 Hooks
│   └── utils/                     # 工具函数
├── package.json                   # Node 依赖
└── vite.config.ts                 # Vite 配置
```

### 📂 docs/ - 文档中心
**所有文档统一管理，详见上文结构**

### 📂 scripts/ - 项目脚本
```
scripts/
├── setup.sh                       # 初始化脚本
├── build.sh                       # 构建脚本
├── deploy.sh                      # 部署脚本
└── clean.sh                       # 清理脚本
```

### 📂 skills/ - Claude AI 技能
```
skills/
├── beautify_mermaid_graph/        # 美化图表
├── create_module_prototype/       # 创建原型
├── generate_api_endpoints/        # 生成API
└── ...
```

### 📂 database/ - 数据库
```
database/
└── migrations/                    # 数据库迁移脚本
```

### 📂 .claude/ - Claude 配置
```
.claude/
├── commands/                      # 自定义命令
├── rules/                         # 代码规范
└── mcp-scores/                    # MCP 评分
```

---

## ⚠️ 待清理的文件/目录

### 可以删除的
1. **backups/** - 备份目录（已在 .gitignore）
2. **FILE_ORGANIZATION_REPORT.md** - 重复的报告
3. **model_files/** - 旧的模型文件目录
4. **logs/** - 根目录的日志（应在 backend/logs/）

### 需要整理的
1. **product/** → 迁移到 `docs/product/`
2. **docs/guides/** → 合并到 `docs/user-guides/`
3. **docs/guidelines/** → 合并到 `docs/development/`
4. **docs/reports/** → 合并到 `docs/testing/`

---

## 🚀 迁移步骤

### 步骤 1: 创建新目录结构
```bash
cd "/Users/raochiyue/Documents/codes/internship/医保平台"
mkdir -p docs/{getting-started,user-guides,development,architecture,api,testing,product,ui}
```

### 步骤 2: 移动文件
```bash
# 快速开始文档
mv SETUP.md docs/getting-started/
mv QUICK_REFERENCE.md docs/getting-started/
mv SUPPORTED_FORMATS.md docs/getting-started/

# 用户指南
mv 真实训练准备指南.md docs/user-guides/
mv REAL_EVALUATION_GUIDE.md docs/user-guides/

# 测试报告
mv QUEUE_SYSTEM_TEST_REPORT.md docs/testing/
mv QUEUE_EXECUTOR_TEST_REPORT.md docs/testing/
mv CLEANUP_REPORT.md docs/testing/

# UI文档
mv UI主题设计说明.md docs/ui/
mv 深色模式使用说明.md docs/ui/
mv 深色模式增强说明.md docs/ui/

# 产品文档（如果保留）
# mv product/* docs/product/
```

### 步骤 3: 更新 README.md
更新所有文档链接，指向新位置

### 步骤 4: 删除重复文件
```bash
rm -f FILE_ORGANIZATION_REPORT.md
rm -rf backups/
```

---

## 📊 整理前后对比

### 整理前 ❌
```
根目录有 12 个 .md 文件（混乱）
文档分散在多个位置
产品文档单独在 product/ 目录
```

### 整理后 ✅
```
根目录只有 2 个文件（README.md, SETUP.md）
所有文档集中在 docs/ 目录
结构清晰，易于查找
```

---

## 🔗 更新文档链接

迁移文件后，需要更新以下位置的链接：

1. **README.md** - 所有文档链接
2. **各个 .md 文件** - 相互引用的链接
3. **代码注释** - 文档链接

---

## ✅ 验证清单

整理完成后，检查：
- [ ] 所有文件已正确移动
- [ ] 文档链接都已更新
- [ ] 根目录只保留必要文件
- [ ] .gitignore 已更新
- [ ] 项目可以正常运行
- [ ] Git 提交更改

---

## 📌 维护建议

### 日常维护
1. **新文档** - 直接放到 docs/ 对应子目录
2. **定期清理** - 删除过时文档
3. **更新索引** - 保持 README.md 文档列表最新

### 文档审查
- 每月检查文档准确性
- 删除重复或过时内容
- 更新缺失的文档

---

## 🎯 总结

通过这个整理方案，你的项目将：

✅ **结构清晰** - 文档分类明确
✅ **易于维护** - 新文件有明确归属
✅ **专业规范** - 符合开源项目标准
✅ **便于协作** - 团队成员快速找到文件

需要我帮你执行文件迁移吗？ 🚀
