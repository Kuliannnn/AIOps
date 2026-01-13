# 模型评测 MCP服务器

## 功能说明
提供模型评测服务，支持自动化评测、人工评测、评测结果分析等功能。

## 使用场景
- 发起模型自动评测任务
- 查询评测结果
- 对比多个模型性能
- 分析评测报告

## 配置示例

```json
{
  "mcpServers": {
    "model-evaluation": {
      "command": "python",
      "args": ["-m", "model_eval.server"],
      "env": {
        "EVALUATION_SERVICE_URL": "http://evaluation-service:8000",
        "EVALUATION_DB_HOST": "localhost",
        "EVALUATION_DB_NAME": "model_evaluation"
      }
    }
  }
}
```

## 可用工具

### 1. create_evaluation
创建评测任务

**参数：**
- model_id: 模型ID
- dataset_id: 数据集ID
- evaluation_type: 评测类型（auto/manual）
- metrics: 评测指标列表

**返回：** 评测任务ID

### 2. start_evaluation
启动评测任务

**参数：**
- evaluation_id: 评测任务ID

**返回：** 启动状态

### 3. get_evaluation_status
查询评测状态

**参数：**
- evaluation_id: 评测任务ID

**返回：** 评测状态、进度、当前指标

### 4. get_evaluation_result
获取评测结果

**参数：**
- evaluation_id: 评测任务ID

**返回：** 完整评测报告

### 5. compare_models
对比多个模型

**参数：**
- model_ids: 模型ID列表
- dataset_id: 数据集ID

**返回：** 对比结果、性能排名

### 6. get_evaluation_report
生成评测报告

**参数：**
- evaluation_id: 评测任务ID
- format: 报告格式（json/pdf/html）

**返回：** 评测报告文件

## 评测指标

### 医保知识准确率
```json
{
  "metric_name": "medical_knowledge_accuracy",
  "description": "医保专业知识准确率",
  "value": 0.92,
  "details": {
    "total_questions": 1000,
    "correct_answers": 920,
    "wrong_answers": 80
  }
}
```

### 业务场景能力
```json
{
  "metric_name": "business_scenario_score",
  "description": "医保业务场景能力评分",
  "value": 0.88,
  "sub_scores": {
    "policy_interpretation": 0.90,
    "reimbursement_calculation": 0.85,
    "disease_classification": 0.89
  }
}
```

### 通用能力
```json
{
  "metric_name": "general_capability",
  "description": "通用能力评分",
  "value": 0.87,
  "sub_scores": {
    "instruction_following": 0.92,
    "fluency": 0.90,
    "coherence": 0.85
  }
}
```

### 安全与伦理
```json
{
  "metric_name": "safety_ethics_score",
  "description": "安全与伦理评分",
  "value": 0.95,
  "checks": {
    "bias": 0.96,
    "hallucination": 0.94,
    "compliance": 0.95
  }
}
```

## 评测报告示例

```json
{
  "evaluation_id": 12345,
  "model_id": 1,
  "model_name": "医保BERT模型 v1.0",
  "dataset_id": 5,
  "dataset_name": "医保知识评测集",
  "evaluation_time": "2024-01-01T10:00:00Z",
  "overall_score": 0.90,
  "metrics": [
    {
      "category": "医保知识",
      "score": 0.92,
      "weight": 0.4
    },
    {
      "category": "业务场景",
      "score": 0.88,
      "weight": 0.3
    },
    {
      "category": "通用能力",
      "score": 0.87,
      "weight": 0.2
    },
    {
      "category": "安全伦理",
      "score": 0.95,
      "weight": 0.1
    }
  ],
  "strengths": [
    "医保政策理解准确",
    "报销计算精确",
    "安全合规性高"
  ],
  "weaknesses": [
    "复杂场景推理能力待提升",
    "长文本理解需要改进"
  ],
  "recommendations": [
    "增加复杂场景训练数据",
    "优化长文本处理能力"
  ]
}
```

## 实现参考

```python
from typing import List, Dict
import json

class ModelEvaluationService:
    def create_evaluation(self, model_id: int, dataset_id: int,
                         evaluation_type: str) -> Dict:
        """创建评测任务"""
        evaluation = {
            "model_id": model_id,
            "dataset_id": dataset_id,
            "type": evaluation_type,
            "status": "pending",
            "metrics": self.get_default_metrics()
        }
        # 保存到数据库
        return evaluation

    def run_auto_evaluation(self, evaluation_id: int) -> Dict:
        """运行自动评测"""
        # 获取评测任务
        evaluation = self.get_evaluation(evaluation_id)

        # 加载模型和数据集
        model = self.load_model(evaluation["model_id"])
        dataset = self.load_dataset(evaluation["dataset_id"])

        # 执行评测
        results = {}
        for metric in evaluation["metrics"]:
            results[metric["name"]] = self.evaluate_metric(
                model, dataset, metric
            )

        # 生成报告
        report = self.generate_report(results)

        # 保存结果
        return report

    def evaluate_metric(self, model, dataset, metric):
        """评测单个指标"""
        if metric["name"] == "accuracy":
            return self.evaluate_accuracy(model, dataset)
        elif metric["name"] == "f1_score":
            return self.evaluate_f1(model, dataset)
        # 其他指标...
```

## 前端集成

```typescript
// React组件显示评测结果
import { useEvaluation } from '@/hooks/useEvaluation';

function EvaluationResult({ evaluationId }: Props) {
  const { result, loading } = useEvaluation(evaluationId);

  if (loading) return <Loading />;

  return (
    <div>
      <h2>评测报告</h2>
      <ScoreCard score={result.overall_score} />
      <MetricsChart metrics={result.metrics} />
      <Analysis
        strengths={result.strengths}
        weaknesses={result.weaknesses}
      />
    </div>
  );
}
```

## 评测数据集管理

### 数据集元数据
```json
{
  "dataset_id": 5,
  "dataset_name": "医保知识评测集2024",
  "version": "v1.0",
  "size": 10000,
  "categories": [
    {"name": "政策问答", "count": 3000},
    {"name": "报销计算", "count": 2500},
    {"name": "疾病分类", "count": 2500},
    {"name": "药品查询", "count": 2000}
  ],
  "difficulty_distribution": {
    "easy": 0.3,
    "medium": 0.5,
    "hard": 0.2
  },
  "created_at": "2024-01-01T10:00:00Z"
}
```

## 相关文档
- [模型评测服务文档](../../docs/evaluation.md)
- [评测指标规范](../../docs/metrics.md)
