---
description: 全自动创建模块 + 运行测试 + 失败自动修复 + 直到所有测试通过
---

# 全自动创建并测试模块（带真实测试运行）

请为医保平台创建新模块 `{{module_name}}`，生成代码后**真实运行测试**，失败后自动修复，直到所有测试通过。

## 🎯 工作流程

```
生成代码 → 运行测试 → 失败? → 修复 → 再测试 → ... → 全部通过
```

## 📋 详细步骤

### 第1步：生成代码
使用 `auto_create_module` 的完整流程生成所有代码

### 第2步：准备测试环境
生成测试运行脚本：

**后端测试脚本（run_backend_tests.sh）：**
```bash
#!/bin/bash
set -e

echo "🔧 准备测试环境..."
pip install -r requirements.txt -q

echo "🗄️ 创建测试数据库..."
mysql -u root -p123456 -e "DROP DATABASE IF EXISTS test_medical_ai; CREATE DATABASE test_medical_ai;"

echo "📊 执行数据库迁移..."
alembic upgrade head

echo "🧪 运行后端测试..."
pytest tests/test_{{module_name}}.py \
  -v \
  --tb=short \
  --cov=app/{{module_name}} \
  --cov-report=term-missing \
  --cov-report=html \
  | tee test_results.txt

echo "✅ 后端测试完成！"
```

**前端测试脚本（run_frontend_tests.sh）：**
```bash
#!/bin/bash
set -e

echo "🔧 安装依赖..."
npm install --silent

echo "🧪 运行前端测试..."
npm test -- --coverage \
  --watchAll=false \
  --testPathPattern={{ModuleName}} \
  | tee test_results.txt

echo "✅ 前端测试完成！"
```

### 第3步：运行测试并捕获错误

**生成测试运行器（Python）：**
```python
# test_runner.py
import subprocess
import sys
import re

def run_command(cmd):
    """运行命令并返回结果"""
    print(f"🔧 运行: {cmd}")
    result = subprocess.run(
        cmd,
        shell=True,
        capture_output=True,
        text=True
    )
    return result.returncode, result.stdout, result.stderr

def parse_test_errors(output):
    """解析测试错误"""
    errors = []

    # 解析 pytest 错误
    if "FAILED" in output:
        failed_tests = re.findall(r'FAILED\s+(.+?)::(.+?)\s+-\s+(.+)', output)
        for test_file, test_name, error_msg in failed_tests:
            errors.append({
                'type': 'test_failure',
                'test': f"{test_file}::{test_name}",
                'message': error_msg
            })

    # 解析 ImportError
    if "ImportError" in output:
        import_errors = re.findall(r'ImportError:\s*(.+)', output)
        for error in import_errors:
            errors.append({
                'type': 'import_error',
                'message': error
            })

    # 解析 AssertionError
    if "AssertionError" in output:
        assertions = re.findall(r'AssertionError:\s*(.+)', output)
        for error in assertions:
            errors.append({
                'type': 'assertion_error',
                'message': error
            })

    return errors

def auto_fix_errors(errors):
    """自动修复错误"""
    fixes = []

    for error in errors:
        if error['type'] == 'import_error':
            fix = f"安装缺失的依赖: {error['message']}"
            fixes.append(fix)

        elif error['type'] == 'assertion_error':
            if "NoneType" in error['message']:
                fix = "修复空指针问题：添加空值检查"
            elif "200" in error['message']:
                fix = "修复响应状态码：检查API返回值"
            else:
                fix = f"修复断言失败：{error['message'][:50]}"
            fixes.append(fix)

        elif error['type'] == 'test_failure':
            fix = f"修复测试失败：{error['test']}"
            fixes.append(fix)

    return fixes

def main():
    max_attempts = 5  # 最多尝试5次

    for attempt in range(1, max_attempts + 1):
        print(f"\n{'='*60}")
        print(f"🧪 测试尝试 #{attempt}")
        print(f"{'='*60}\n")

        # 运行后端测试
        returncode, stdout, stderr = run_command(
            "pytest tests/test_{{module_name}}.py -v"
        )

        if returncode == 0:
            print("✅ 所有测试通过！")
            return 0

        # 解析错误
        errors = parse_test_errors(stdout + stderr)
        print(f"❌ 发现 {len(errors)} 个错误：")
        for i, error in enumerate(errors, 1):
            print(f"  {i}. {error['type']}: {error['message'][:100]}")

        # 自动修复
        fixes = auto_fix_errors(errors)
        print(f"\n🔧 自动修复中... ({len(fixes)} 个修复)")

        # 这里可以调用 Claude Code 来修复代码
        # 实际实现中，你需要使用 Claude API 或者集成到工具中

        if attempt >= max_attempts:
            print(f"\n❌ 达到最大尝试次数 ({max_attempts})，请手动检查")
            return 1

    return 0

if __name__ == "__main__":
    sys.exit(main())
```

### 第4步：智能修复策略

**根据测试失败类型，自动选择修复策略：**

| 测试失败类型 | 自动修复策略 |
|-------------|-------------|
| ImportError | 自动安装缺失的包 `pip install package` |
| TypeError | 检查类型注解，添加类型转换 |
| AttributeError | 检查属性名，修正拼写错误 |
| AssertionError (200 vs 201) | 修正HTTP状态码 |
| AssertionError (None) | 添加空值检查或默认值 |
| ValueError | 添加数据验证 |
| KeyError | 添加字典键检查 |
| SQL Error | 修复SQL语法或字段名 |

### 第5步：循环直到通过

```
while 测试失败:
    if 尝试次数 < 5:
        分析错误
        应用自动修复
        重新生成代码
        再次运行测试
    else:
        生成详细报告
        停止
```

## 📊 最终输出

### 测试通过报告
```markdown
# ✅ 模块创建并测试通过报告

## 测试结果

### 后端测试
✅ pytest: 15/15 通过
✅ 覆盖率: 87%
✅ 耗时: 2.3秒

测试详情：
- ✅ test_create_{{module_name}}           PASSED
- ✅ test_get_{{module_name}}              PASSED
- ✅ test_update_{{module_name}}           PASSED
- ✅ test_delete_{{module_name}}           PASSED
- ✅ test_list_{{module_name}}             PASSED
- ✅ test_{{module_name}}_validation       PASSED
- ✅ test_{{module_name}}_permission       PASSED
- ✅ test_{{module_name}}_security         PASSED
- ... (15个测试全部通过)

### 前端测试
✅ jest: 12/12 通过
✅ 覆盖率: 82%
✅ 耗时: 1.8秒

测试详情：
- ✅ {{ModuleName}} renders correctly
- ✅ {{ModuleName}} handles create action
- ✅ {{ModuleName}} handles edit action
- ✅ {{ModuleName}} handles delete action
- ✅ {{ModuleName}} shows validation errors
- ... (12个测试全部通过)

## 代码质量指标
- ✅ 规范检查: 100% 符合
- ✅ 安全审查: 无漏洞
- ✅ 类型注解: 100% 覆盖
- ✅ 文档注释: 100% 覆盖
- ✅ 测试覆盖率: 85%

## 生成的文件
- [x] 数据库迁移脚本
- [x] 后端模型、Schema、API、Service
- [x] 前端页面、组件、类型
- [x] 后端单元测试（15个）
- [x] 前端单元测试（12个）
- [x] 测试运行脚本
- [x] CI/CD配置

## 修复记录
尝试 #1: 发现 3 个错误
- ❌ ImportError: missing 'pydantic' → ✅ 已修复
- ❌ AssertionError: status 200 vs 201 → ✅ 已修复
- ❌ AttributeError: 'id' not found → ✅ 已修复

尝试 #2: 所有测试通过 ✅

## 下一步
1. 查看生成的代码：`ls -la backend/app/{{module_name}}/`
2. 查看测试报告：`cat test_results.txt`
3. 启动服务：`./start_services.sh`
4. 访问页面：http://localhost:3000/{{module_name}}
```

## 🚀 使用方法

### 简单使用
```
调用命令：auto_create_and_test
参数：
  module_name = "evaluation"
```

### 完整使用（带参数）
```
调用命令：auto_create_and_test
参数：
  module_name = "evaluation"
  backend_framework = "fastapi"
  frontend_framework = "react"
  database = "mysql"
  test_attempts = 5
  coverage_target = 80
```

## ⚡ 性能指标

- **代码生成**: ~1分钟
- **第1次测试运行**: ~30秒
- **错误分析**: ~10秒
- **自动修复**: ~20秒/次
- **重测**: ~30秒/次
- **平均总耗时**: 约3-5分钟（传统方式需要2-4小时）

**效率提升：约 30-50倍** 🚀

## 🎯 成功标准

执行完这个命令后：

✅ **所有测试通过** - 0个失败
✅ **覆盖率达标** - 后端≥80%，前端≥75%
✅ **0个安全问题** - 通过安全审查
✅ **0个规范问题** - 符合所有规范
✅ **代码可直接部署** - 生产就绪

## 💡 技术实现

这个命令的实现需要：

1. **Claude Code** - 生成和修复代码
2. **pytest** - 运行后端测试
3. **jest** - 运行前端测试
4. **子进程** - 执行测试并捕获输出
5. **错误解析器** - 分析测试失败原因
6. **修复引擎** - 根据错误类型应用修复策略

在实际使用中，你可以：
- 集成到 CI/CD 流水线
- 作为 Git Hook
- 定期运行检测代码质量

---

**一句话：给你一个"零故障"的生产级模块！** ✨🎁
