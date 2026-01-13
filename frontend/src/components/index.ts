/**
 * 可视化组件统一导出
 * V1.9 前端增强
 */

// 训练曲线图表
export { TrainingCurveChart } from './TrainingCurveChart';
export type { TrainingCurveChartProps } from './TrainingCurveChart';

// 评估指标图表
export { EvaluationMetricsChart } from './EvaluationMetricsChart';
export type { EvaluationMetricsChartProps } from './EvaluationMetricsChart';

// 任务进度显示
export {
  TaskProgressDisplay,
  TrainingProgressDisplay,
  EvaluationProgressDisplay,
  DeploymentProgressDisplay
} from './TaskProgressDisplay';
export type {
  TaskProgressDisplayProps,
  TrainingProgressDisplayProps,
  EvaluationProgressDisplayProps,
  DeploymentProgressDisplayProps
} from './TaskProgressDisplay';

// 部署日志展示
export {
  DeploymentLogDisplay,
  DeploymentDetailPanel
} from './DeploymentLogDisplay';
export type {
  DeploymentLogDisplayProps
} from './DeploymentLogDisplay';
