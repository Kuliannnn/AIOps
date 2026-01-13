# GPU监控 MCP服务器

## 功能说明
实时监控GPU资源使用情况，包括GPU利用率、显存占用、温度等信息。

## 使用场景
- 查询GPU集群资源状态
- 监控训练任务GPU使用
- GPU资源调度
- 异常告警

## 配置示例

```json
{
  "mcpServers": {
    "gpu-monitor": {
      "command": "python",
      "args": ["-m", "gpu_monitor.server"],
      "env": {
        "GPU_CLUSTER_URL": "http://gpu-cluster.internal:8080",
        "GPU_MONITOR_INTERVAL": "5",
        "ALERT_THRESHOLD": "90"
      }
    }
  }
}
```

## 可用工具

### 1. list_nodes
列出所有计算节点

**参数：**
- status: 节点状态过滤（active/inactive/all）

**返回：** 节点列表、节点状态、GPU数量

### 2. get_node_status
获取单个节点详细信息

**参数：**
- node_id: 节点ID

**返回：** GPU详情、利用率、温度、显存

### 3. get_gpu_usage
获取GPU使用情况

**参数：**
- node_id: 节点ID
- gpu_id: GPU编号（可选）

**返回：** 利用率、显存使用、进程列表

### 4. list_gpu_processes
列出GPU上的运行进程

**参数：**
- node_id: 节点ID
- gpu_id: GPU编号

**返回：** 进程列表、PID、用户、显存占用

### 5. get_cluster_metrics
获取集群整体指标

**参数：** 无

**返回：** 总GPU数、可用GPU、平均利用率

## 数据结构

### 节点信息
```json
{
  "node_id": "gpu-node-01",
  "node_name": "GPU计算节点01",
  "status": "active",
  "ip_address": "192.168.1.100",
  "gpu_count": 8,
  "gpu_type": "NVIDIA A100",
  "total_memory": 320,
  "available_memory": 128
}
```

### GPU信息
```json
{
  "gpu_id": 0,
  "gpu_name": "NVIDIA A100-SXM4-40GB",
  "utilization": 85.5,
  "memory_used": 35,
  "memory_total": 40,
  "temperature": 72,
  "power_usage": 320,
  "processes": [
    {
      "pid": 12345,
      "user": "zhang_san",
      "command": "python train.py",
      "gpu_memory": 20,
      "cpu_usage": 45.2
    }
  ]
}
```

## 实现参考

```python
# GPU监控服务器实现
import subprocess
import json

class GPUMonitor:
    def get_gpu_status(self, node_id):
        # 使用nvidia-smi查询GPU状态
        cmd = f"ssh {node_id} nvidia-smi --query-gpu=index,name,utilization.gpu,memory.used,memory.total,temperature.gpu --format=csv,noheader,nounits"
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        return self.parse_gpu_output(result.stdout)

    def list_processes(self, node_id, gpu_id):
        cmd = f"ssh {node_id} nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv,noheader,nounits -i {gpu_id}"
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        return self.parse_process_output(result.stdout)
```

## 集成NVIDIA GPU Cloud

```python
from py3nvml import nvmlDeviceGetHandleByIndex, nvmlDeviceGetUtilizationRates

def get_nvidia_gpu_info():
    nvmlInit()
    device_count = nvmlDeviceGetCount()
    gpus = []

    for i in range(device_count):
        handle = nvmlDeviceGetHandleByIndex(i)
        utilization = nvmlDeviceGetUtilizationRates(handle)
        gpus.append({
            "gpu_id": i,
            "gpu_utilization": utilization.gpu,
            "memory_utilization": utilization.memory
        })

    nvmlShutdown()
    return gpus
```

## 告警规则

```yaml
alerts:
  - name: HighGPUUtilization
    condition: gpu_utilization > 95
    duration: 10m
    severity: warning

  - name: GPUOverheating
    condition: temperature > 85
    duration: 5m
    severity: critical

  - name: OutOfMemory
    condition: memory_usage > 0.95
    duration: 5m
    severity: warning
```

## 前端集成

```typescript
// React组件显示GPU状态
import { useGPUMonitor } from '@/hooks/useGPUMonitor';

function GPUStatus() {
  const { nodes, loading } = useGPUMonitor();

  return (
    <div>
      {nodes.map(node => (
        <GPUCard key={node.node_id} node={node} />
      ))}
    </div>
  );
}
```

## 相关文档
- [NVIDIA GPU监控文档](https://developer.nvidia.com/nvml)
- [监控系统文档](../../docs/monitoring.md)
