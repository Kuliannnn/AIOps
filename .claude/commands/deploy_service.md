---
description: 部署医保平台服务到生产环境
---

# 部署服务

请将医保平台服务部署到 `{{environment}}` 环境。

## 环境信息

**部署环境：** `{{environment}}` (dev/staging/prod)
**服务名称：** `{{service_name}}`
**部署版本：** `{{version}}`
**部署区域：** `{{region}}`

## 部署前准备

### 1. 代码检查
- [ ] 代码已合并到主分支
- [ ] 所有测试已通过
- [ ] 代码审查已完成
- [ ] 安全扫描已通过
- [ ] 版本号已更新

### 2. 配置检查
- [ ] 环境变量已配置
- [ ] 数据库连接已配置
- [ ] 第三方服务密钥已配置
- [ ] 日志配置已设置
- [ ] 监控告警已配置

### 3. 依赖检查
- [ ] 依赖包已安装
- [ ] 数据库迁移脚本已准备
- [ ] 静态资源已构建
- [ ] Docker镜像已构建

## 要求

### 1. 构建阶段
```bash
# 前端构建
cd frontend
npm install
npm run build
npm run test

# 后端构建
cd backend
pip install -r requirements.txt
python -m pytest

# Docker构建
docker build -t medical-ai-platform:{{version}} .
docker push registry.example.com/medical-ai-platform:{{version}}
```

### 2. 数据库迁移
```bash
# 备份数据库
python scripts/backup_db.py

# 执行迁移
alembic upgrade head

# 验证迁移
python scripts/verify_migration.py
```

### 3. 部署步骤
**Kubernetes部署：**
```yaml
# deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{service_name}}
  namespace: medical-ai
spec:
  replicas: 3
  selector:
    matchLabels:
      app: {{service_name}}
  template:
    metadata:
      labels:
        app: {{service_name}}
        version: {{version}}
    spec:
      containers:
      - name: backend
        image: registry.example.com/{{service_name}}:{{version}}
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: db-secret
              key: url
        resources:
          requests:
            memory: "512Mi"
            cpu: "500m"
          limits:
            memory: "1Gi"
            cpu: "1000m"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /ready
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
```

### 4. 健康检查
- /health - 健康检查端点
- /ready - 就绪检查端点
- /metrics - 监控指标端点

### 5. 监控配置
```yaml
# Prometheus监控
scrape_configs:
  - job_name: '{{service_name}}'
    metrics_path: '/metrics'
    static_configs:
      - targets: ['{{service_name}}:8000']
```

### 6. 日志配置
```yaml
# 日志收集
fluentd:
  log_path: /var/log/medical-ai/*.log
  output: elasticsearch
  index: medical-ai-{{environment}}
```

### 7. 告警配置
```yaml
# 告警规则
alerts:
  - name: ServiceDown
    condition: up == 0
    duration: 1m
    severity: critical

  - name: HighErrorRate
    condition: error_rate > 0.05
    duration: 5m
    severity: warning

  - name: HighResponseTime
    condition: response_time > 1s
    duration: 5m
    severity: warning
```

## 部署流程

### 1. 滚动更新
```bash
# Kubernetes滚动更新
kubectl set image deployment/{{service_name}} \
  {{service_name}}=registry.example.com/{{service_name}}:{{version}} \
  -n medical-ai

# 查看更新状态
kubectl rollout status deployment/{{service_name}} -n medical-ai
```

### 2. 蓝绿部署
```bash
# 部署新版本到绿色环境
kubectl apply -f deployment-green.yaml

# 验证绿色环境
kubectl get pods -l app={{service_name}},env=green

# 切换流量到绿色环境
kubectl apply -f service-green.yaml
```

### 3. 灰度发布
```bash
# 部署新版本（初始10%流量）
kubectl apply -f deployment-canary.yaml

# 逐步增加流量
kubectl patch service {{service_name}} -p '{"spec":{"selector":{"version":"{{version}}","canary":"true"}}}'

# 监控指标，确认无问题后全量发布
```

## 验证测试

### 1. 健康检查
```bash
curl http://{{service_name}}.medical-ai.svc.cluster.local:8000/health
```

### 2. 接口测试
```bash
# 测试登录接口
curl -X POST http://{{service_name}}/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"test","password":"123456"}'

# 测试业务接口
curl http://{{service_name}}/api/v1/models \
  -H "Authorization: Bearer $TOKEN"
```

### 3. 性能测试
```bash
# 压力测试
ab -n 1000 -c 10 http://{{service_name}}/api/v1/models
```

### 4. 日志检查
```bash
# 查看日志
kubectl logs -f deployment/{{service_name}} -n medical-ai

# 查看错误日志
kubectl logs deployment/{{service_name}} -n medical-ai | grep ERROR
```

## 回滚方案

### 1. 快速回滚
```bash
# Kubernetes回滚
kubectl rollout undo deployment/{{service_name}} -n medical-ai

# 回滚到指定版本
kubectl rollout undo deployment/{{service_name}} --to-revision=3
```

### 2. 数据库回滚
```bash
# 数据库迁移回滚
alembic downgrade -1
```

### 3. 完整回滚流程
```bash
# 1. 停止服务
kubectl scale deployment/{{service_name}} --replicas=0

# 2. 回滚代码
git checkout {{previous_version}}

# 3. 重新构建和部署
docker build -t {{service_name}}:{{previous_version}} .
kubectl apply -f deployment.yaml

# 4. 回滚数据库
alembic downgrade -1

# 5. 恢复服务
kubectl scale deployment/{{service_name}} --replicas=3
```

## 输出

请提供：
1. 完整的部署脚本
2. Kubernetes配置文件
3. 监控配置
4. 告警配置
5. 验证测试脚本
6. 回滚脚本
7. 部署文档

## 注意事项
- [ ] 生产环境部署需要在低峰期进行
- [ ] 提前通知所有相关人员
- [ ] 准备好回滚方案
- [ ] 监控部署过程
- [ ] 验证部署结果
- [ ] 记录部署日志
- [ ] 更新部署文档

## 部署后检查清单
- [ ] 所有Pod运行正常
- [ ] 健康检查通过
- [ ] 接口响应正常
- [ ] 日志无异常
- [ ] 监控指标正常
- [ ] 告警规则生效
- [ ] 性能符合预期
- [ ] 通知相关人员部署完成

## 相关文档
- [运维文档](../docs/operations.md)
- [监控告警文档](../docs/monitoring.md)
- [应急响应文档](../docs/emergency.md)
