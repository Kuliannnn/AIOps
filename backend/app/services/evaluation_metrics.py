"""
高级评估指标计算模块

支持计算各种高级评估指标:
- 混淆矩阵 (Confusion Matrix)
- ROC曲线和AUC (ROC Curve & AUC)
- 精确率-召回率曲线 (Precision-Recall Curve)
- Kappa系数 (Cohen's Kappa)
- 以及其他分类指标
"""
import numpy as np
from typing import Dict, List, Tuple, Optional, Any
from sklearn.metrics import (
    confusion_matrix,
    roc_curve,
    auc,
    precision_recall_curve,
    average_precision_score,
    cohen_kappa_score,
    classification_report
)
import logging

logger = logging.getLogger(__name__)


class EvaluationMetrics:
    """高级评估指标计算器"""

    @staticmethod
    def compute_confusion_matrix(
        y_true: np.ndarray,
        y_pred: np.ndarray,
        labels: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        计算混淆矩阵

        Args:
            y_true: 真实标签
            y_pred: 预测标签
            labels: 标签名称列表

        Returns:
            包含混淆矩阵和统计信息的字典
        """
        try:
            # 如果没有提供标签名称，自动推断
            if labels is None:
                unique_labels = sorted(list(set(y_true) | set(y_pred)))
                labels = [str(label) for label in unique_labels]
            else:
                # 将标签名称转换为数值标签(如果需要)
                label_to_index = {label: i for i, label in enumerate(labels)}
                # 确保所有标签都在标签列表中
                unique_in_data = sorted(list(set(y_true) | set(y_pred)))
                if not all(str(l) in labels for l in unique_in_data):
                    # 如果数据中有标签不在提供的labels中,更新labels
                    all_labels = sorted(list(set(labels) | set([str(l) for l in unique_in_data])))
                    labels = all_labels

            # 计算混淆矩阵
            cm = confusion_matrix(y_true, y_pred, labels=range(len(labels)) if labels else None)

            # 计算各项指标
            if cm.shape == (2, 2):
                # 二分类情况
                tn, fp, fn, tp = cm.ravel()
                result = {
                    "matrix": cm.tolist(),
                    "labels": labels,
                    "true_positives": int(tp),
                    "true_negatives": int(tn),
                    "false_positives": int(fp),
                    "false_negatives": int(fn),
                    "sensitivity": float(tp / (tp + fn)) if (tp + fn) > 0 else 0.0,
                    "specificity": float(tn / (tn + fp)) if (tn + fp) > 0 else 0.0,
                    "precision": float(tp / (tp + fp)) if (tp + fp) > 0 else 0.0,
                    "negative_predictive_value": float(tn / (tn + fn)) if (tn + fn) > 0 else 0.0,
                }
            else:
                # 多分类情况
                result = {
                    "matrix": cm.tolist(),
                    "labels": labels,
                    "class_metrics": {}
                }

                # 计算每个类别的指标
                for i, label in enumerate(labels):
                    tp = cm[i, i]
                    fp = cm[:, i].sum() - tp
                    fn = cm[i, :].sum() - tp
                    tn = cm.sum() - tp - fp - fn

                    result["class_metrics"][label] = {
                        "true_positives": int(tp),
                        "true_negatives": int(tn),
                        "false_positives": int(fp),
                        "false_negatives": int(fn),
                        "precision": float(tp / (tp + fp)) if (tp + fp) > 0 else 0.0,
                        "recall": float(tp / (tp + fn)) if (tp + fn) > 0 else 0.0,
                        "f1_score": float(2 * tp / (2 * tp + fp + fn)) if (2 * tp + fp + fn) > 0 else 0.0
                    }

            logger.info(f"✓ 混淆矩阵计算完成: {cm.shape}")
            return result

        except Exception as e:
            logger.error(f"✗ 混淆矩阵计算失败: {e}")
            return {
                "error": str(e),
                "matrix": [],
                "labels": labels
            }

    @staticmethod
    def compute_roc_auc(
        y_true: np.ndarray,
        y_proba: np.ndarray,
        pos_label: Any = 1
    ) -> Dict[str, Any]:
        """
        计算ROC曲线和AUC

        Args:
            y_true: 真实标签
            y_proba: 预测概率 (正类的概率)
            pos_label: 正类标签

        Returns:
            包含ROC曲线数据和AUC的字典
        """
        try:
            # 计算ROC曲线
            fpr, tpr, thresholds = roc_curve(y_true, y_proba, pos_label=pos_label)

            # 计算AUC
            roc_auc = auc(fpr, tpr)

            # 计算最佳阈值 (Youden's J统计量)
            youden_j = tpr - fpr
            best_idx = np.argmax(youden_j)
            best_threshold = float(thresholds[best_idx])
            best_sensitivity = float(tpr[best_idx])
            best_specificity = float(1 - fpr[best_idx])

            result = {
                "fpr": fpr.tolist(),
                "tpr": tpr.tolist(),
                "thresholds": thresholds.tolist(),
                "auc": float(roc_auc),
                "best_threshold": best_threshold,
                "best_sensitivity": best_sensitivity,
                "best_specificity": best_specificity,
                "interpretation": EvaluationMetrics._interpret_auc(roc_auc)
            }

            logger.info(f"✓ ROC/AUC计算完成: AUC={roc_auc:.4f}")
            return result

        except Exception as e:
            logger.error(f"✗ ROC/AUC计算失败: {e}")
            return {
                "error": str(e),
                "auc": 0.0,
                "fpr": [],
                "tpr": []
            }

    @staticmethod
    def _interpret_auc(auc: float) -> str:
        """解释AUC值"""
        if auc >= 0.9:
            return "优秀 (Excellent)"
        elif auc >= 0.8:
            return "良好 (Good)"
        elif auc >= 0.7:
            return "一般 (Fair)"
        elif auc >= 0.6:
            return "较差 (Poor)"
        else:
            return "失败 (Fail)"

    @staticmethod
    def compute_pr_curve(
        y_true: np.ndarray,
        y_proba: np.ndarray,
        pos_label: Any = 1
    ) -> Dict[str, Any]:
        """
        计算精确率-召回率曲线

        Args:
            y_true: 真实标签
            y_proba: 预测概率 (正类的概率)
            pos_label: 正类标签

        Returns:
            包含PR曲线数据和平均精确率的字典
        """
        try:
            # 计算PR曲线
            precision, recall, thresholds = precision_recall_curve(y_true, y_proba, pos_label=pos_label)

            # 计算平均精确率
            ap = average_precision_score(y_true, y_proba, pos_label=pos_label)

            # 计算F1分数曲线
            f1_scores = []
            for p, r in zip(precision, recall):
                if p + r > 0:
                    f1_scores.append(2 * p * r / (p + r))
                else:
                    f1_scores.append(0.0)

            # 找到最佳F1分数点
            best_f1_idx = np.argmax(f1_scores)
            best_threshold = float(thresholds[best_f1_idx]) if best_f1_idx < len(thresholds) else 1.0
            best_f1 = float(f1_scores[best_f1_idx])

            result = {
                "precision": precision.tolist(),
                "recall": recall.tolist(),
                "thresholds": thresholds.tolist(),
                "ap": float(ap),
                "f1_scores": f1_scores,
                "best_threshold": best_threshold,
                "best_f1_score": best_f1,
                "interpretation": EvaluationMetrics._interpret_ap(ap)
            }

            logger.info(f"✓ PR曲线计算完成: AP={ap:.4f}")
            return result

        except Exception as e:
            logger.error(f"✗ PR曲线计算失败: {e}")
            return {
                "error": str(e),
                "ap": 0.0,
                "precision": [],
                "recall": []
            }

    @staticmethod
    def _interpret_ap(ap: float) -> str:
        """解释平均精确率值"""
        if ap >= 0.9:
            return "优秀 (Excellent)"
        elif ap >= 0.8:
            return "良好 (Good)"
        elif ap >= 0.7:
            return "一般 (Fair)"
        elif ap >= 0.6:
            return "较差 (Poor)"
        else:
            return "失败 (Fail)"

    @staticmethod
    def compute_kappa(
        y_true: np.ndarray,
        y_pred: np.ndarray,
        weights: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        计算Cohen's Kappa系数

        Args:
            y_true: 真实标签
            y_pred: 预测标签
            weights: 权重类型 ('linear', 'quadratic', 或 None)

        Returns:
            包含Kappa系数和解释的字典
        """
        try:
            kappa = cohen_kappa_score(y_true, y_pred, weights=weights)

            result = {
                "kappa": float(kappa),
                "weights": weights or "None",
                "interpretation": EvaluationMetrics._interpret_kappa(kappa)
            }

            logger.info(f"✓ Kappa系数计算完成: Kappa={kappa:.4f}")
            return result

        except Exception as e:
            logger.error(f"✗ Kappa系数计算失败: {e}")
            return {
                "error": str(e),
                "kappa": 0.0,
                "interpretation": "计算失败"
            }

    @staticmethod
    def _interpret_kappa(kappa: float) -> str:
        """解释Kappa系数 (Landis & Koch, 1977)"""
        if kappa < 0.0:
            return "无一致性 (Poor Agreement)"
        elif kappa <= 0.20:
            return "轻微一致性 (Slight Agreement)"
        elif kappa <= 0.40:
            return "一般一致性 (Fair Agreement)"
        elif kappa <= 0.60:
            return "中等一致性 (Moderate Agreement)"
        elif kappa <= 0.80:
            return "强一致性 (Substantial Agreement)"
        else:
            return "几乎完全一致 (Almost Perfect Agreement)"

    @staticmethod
    def compute_all_metrics(
        y_true: np.ndarray,
        y_pred: np.ndarray,
        y_proba: Optional[np.ndarray] = None,
        labels: Optional[List[str]] = None,
        pos_label: Any = 1
    ) -> Dict[str, Any]:
        """
        计算所有高级评估指标

        Args:
            y_true: 真实标签
            y_pred: 预测标签
            y_proba: 预测概率 (可选，用于ROC和PR曲线)
            labels: 标签名称列表
            pos_label: 正类标签

        Returns:
            包含所有评估指标的字典
        """
        logger.info("🎯 开始计算所有高级评估指标...")

        result = {
            "confusion_matrix": EvaluationMetrics.compute_confusion_matrix(y_true, y_pred, labels),
        }

        # 如果提供了概率，计算ROC和PR曲线
        if y_proba is not None:
            result["roc_auc"] = EvaluationMetrics.compute_roc_auc(y_true, y_proba, pos_label)
            result["pr_curve"] = EvaluationMetrics.compute_pr_curve(y_true, y_proba, pos_label)

        # 计算Kappa系数
        result["kappa"] = EvaluationMetrics.compute_kappa(y_true, y_pred)

        # 生成分类报告
        try:
            report = classification_report(
                y_true,
                y_pred,
                target_names=labels,
                output_dict=True,
                zero_division=0
            )
            result["classification_report"] = report
        except Exception as e:
            logger.warning(f"分类报告生成失败: {e}")
            result["classification_report"] = {"error": str(e)}

        logger.info("✅ 所有高级评估指标计算完成")
        return result

    @staticmethod
    def generate_summary(metrics: Dict[str, Any]) -> str:
        """
        生成评估摘要

        Args:
            metrics: 所有评估指标字典

        Returns:
            评估摘要文本
        """
        summary_lines = ["=" * 60, "📊 评估结果摘要", "=" * 60]

        # 混淆矩阵摘要
        if "confusion_matrix" in metrics and "error" not in metrics["confusion_matrix"]:
            cm_data = metrics["confusion_matrix"]
            summary_lines.append("\n🎯 混淆矩阵:")
            summary_lines.append(f"  真阳性 (TP): {cm_data.get('true_positives', 'N/A')}")
            summary_lines.append(f"  真阴性 (TN): {cm_data.get('true_negatives', 'N/A')}")
            summary_lines.append(f"  假阳性 (FP): {cm_data.get('false_positives', 'N/A')}")
            summary_lines.append(f"  假阴性 (FN): {cm_data.get('false_negatives', 'N/A')}")

        # ROC/AUC摘要
        if "roc_auc" in metrics and "error" not in metrics["roc_auc"]:
            roc_data = metrics["roc_auc"]
            summary_lines.append(f"\n📈 ROC曲线:")
            summary_lines.append(f"  AUC: {roc_data['auc']:.4f} - {roc_data.get('interpretation', '')}")
            summary_lines.append(f"  最佳阈值: {roc_data.get('best_threshold', 'N/A'):.4f}")

        # PR曲线摘要
        if "pr_curve" in metrics and "error" not in metrics["pr_curve"]:
            pr_data = metrics["pr_curve"]
            summary_lines.append(f"\n📊 PR曲线:")
            summary_lines.append(f"  平均精确率 (AP): {pr_data['ap']:.4f} - {pr_data.get('interpretation', '')}")
            summary_lines.append(f"  最佳F1分数: {pr_data.get('best_f1_score', 'N/A'):.4f}")

        # Kappa摘要
        if "kappa" in metrics and "error" not in metrics["kappa"]:
            kappa_data = metrics["kappa"]
            summary_lines.append(f"\n🎯 Kappa系数:")
            summary_lines.append(f"  Kappa: {kappa_data['kappa']:.4f} - {kappa_data.get('interpretation', '')}")

        summary_lines.append("=" * 60)
        return "\n".join(summary_lines)


# 便捷函数
def compute_metrics(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    y_proba: Optional[np.ndarray] = None,
    labels: Optional[List[str]] = None
) -> Dict[str, Any]:
    """
    便捷函数：计算所有评估指标

    Args:
        y_true: 真实标签
        y_pred: 预测标签
        y_proba: 预测概率 (可选)
        labels: 标签名称列表

    Returns:
        所有评估指标字典
    """
    return EvaluationMetrics.compute_all_metrics(y_true, y_pred, y_proba, labels)
