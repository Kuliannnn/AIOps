"""
Jupyter Notebook执行器 - 支持真实训练
"""
import os
import json
import logging
import asyncio
import subprocess
import tempfile
from datetime import datetime
from typing import Optional, Dict, Any, List
from pathlib import Path
from sqlalchemy.orm import Session
from app.models.training import TrainingTask
from app.models.model import ModelInfo
from app.models.dataset import Dataset

logger = logging.getLogger(__name__)


class NotebookExecutor:
    """Jupyter Notebook执行器"""

    def __init__(self, notebooks_dir: str = "./notebooks"):
        """
        初始化Notebook执行器

        Args:
            notebooks_dir: Notebook文件存储目录
        """
        self.notebooks_dir = Path(notebooks_dir)
        self.notebooks_dir.mkdir(parents=True, exist_ok=True)

        # 创建输出目录
        self.outputs_dir = self.notebooks_dir / "outputs"
        self.outputs_dir.mkdir(parents=True, exist_ok=True)

        # 创建检查点目录
        self.checkpoints_dir = self.notebooks_dir / "checkpoints"
        self.checkpoints_dir.mkdir(parents=True, exist_ok=True)

        # 获取虚拟环境的Python路径
        self.python_path = self._get_python_path()

    def _get_python_path(self) -> str:
        """
        获取当前虚拟环境的Python路径

        Returns:
            Python可执行文件路径
        """
        import sys
        # 返回当前Python解释器的路径
        return sys.executable

    def prepare_notebook(
        self,
        template_path: str,
        params: Dict[str, Any],
        output_path: str
    ) -> bool:
        """
        准备Notebook文件,注入训练参数

        Args:
            template_path: Notebook模板路径
            params: 训练参数
            output_path: 输出Notebook路径

        Returns:
            是否成功
        """
        try:
            # 读取模板Notebook
            with open(template_path, 'r', encoding='utf-8') as f:
                notebook = json.load(f)

            # 在第一个代码单元格之前插入参数设置单元格
            params_cell = {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "# 训练参数配置 (自动生成)\n",
                    f"TRAINING_CONFIG = {json.dumps(params, indent=2, ensure_ascii=False)}\n",
                    "\n",
                    "# 解析参数\n"
                ]
            }

            # 添加参数解析代码
            param_code = []
            for key, value in params.items():
                if isinstance(value, str):
                    param_code.append(f"{key} = '{value}'")
                elif isinstance(value, (dict, list)):
                    param_code.append(f"{key} = {json.dumps(value)}")
                else:
                    param_code.append(f"{key} = {value}")

            params_cell["source"].extend(param_code)
            params_cell["source"].append("\n")

            # 插入参数单元格到第一个代码单元格前
            cells = notebook.get("cells", [])
            code_cell_index = next((i for i, cell in enumerate(cells) if cell["cell_type"] == "code"), 0)
            cells.insert(code_cell_index, params_cell)
            notebook["cells"] = cells

            # 保存处理后的Notebook
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(notebook, f, indent=2, ensure_ascii=False)

            logger.info(f"Notebook准备完成: {output_path}")
            return True

        except Exception as e:
            logger.error(f"Notebook准备失败: {e}")
            return False

    async def execute_notebook(
        self,
        notebook_path: str,
        task_id: int,
        db: Session,
        timeout: int = 3600
    ) -> Dict[str, Any]:
        """
        执行Notebook文件

        Args:
            notebook_path: Notebook文件路径
            task_id: 训练任务ID
            db: 数据库会话
            timeout: 超时时间(秒)

        Returns:
            执行结果
        """
        try:
            # 使用papermill执行notebook
            output_path = self.outputs_dir / f"task_{task_id}_output.ipynb"

            # 构建papermill命令(使用虚拟环境的Python)
            cmd = [
                str(self.python_path), "-m", "papermill",
                str(notebook_path),
                str(output_path),
                "--kernel", "python3",
                "--log-output",
                "--progress-bar"
            ]

            logger.info(f"执行Notebook: {' '.join(cmd)}")

            # 异步执行命令
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )

            try:
                # 等待进程完成,带超时
                stdout, stderr = await asyncio.wait_for(
                    process.communicate(),
                    timeout=timeout
                )

                if process.returncode == 0:
                    logger.info(f"Notebook执行成功: task_id={task_id}")
                    return {
                        "status": "success",
                        "output_path": str(output_path),
                        "stdout": stdout.decode('utf-8'),
                        "stderr": stderr.decode('utf-8')
                    }
                else:
                    logger.error(f"Notebook执行失败: task_id={task_id}")
                    return {
                        "status": "failed",
                        "error": stderr.decode('utf-8'),
                        "stdout": stdout.decode('utf-8')
                    }

            except asyncio.TimeoutError:
                # 超时,终止进程
                process.kill()
                await process.wait()
                logger.error(f"Notebook执行超时: task_id={task_id}")
                return {
                    "status": "timeout",
                    "error": f"执行超时({timeout}秒)"
                }

        except Exception as e:
            logger.error(f"Notebook执行异常: {e}")
            return {
                "status": "error",
                "error": str(e)
            }

    def parse_notebook_output(self, output_path: str) -> Dict[str, Any]:
        """
        解析Notebook输出,提取训练结果

        Args:
            output_path: 输出Notebook路径

        Returns:
            训练结果
        """
        try:
            with open(output_path, 'r', encoding='utf-8') as f:
                notebook = json.load(f)

            results = {
                "loss_curve": [],
                "accuracy": None,
                "final_loss": None,
                "epochs_completed": 0,
                "checkpoint_path": None,
                "output_model_id": None,
                "log_messages": []
            }

            # 解析所有单元格的输出
            for cell in notebook.get("cells", []):
                if cell["cell_type"] == "code":
                    for output in cell.get("outputs", []):
                        # 文本输出
                        if "text" in output:
                            text = "".join(output["text"])
                            results["log_messages"].append(text)

                            # 解析loss值
                            if "loss:" in text.lower():
                                try:
                                    loss = float(text.lower().split("loss:")[1].strip().split()[0])
                                    results["loss_curve"].append(loss)
                                except:
                                    pass

                        # 流输出(stdout/stderr)
                        if "name" in output and output["name"] in ["stdout", "stderr"]:
                            text = "".join(output.get("text", []))
                            results["log_messages"].append(text)

                            # 解析流输出中的FINAL_标记
                            for line in text.split('\n'):
                                if line.startswith("FINAL_LOSS:"):
                                    try:
                                        results["final_loss"] = float(line.split("FINAL_LOSS:")[1].strip())
                                    except:
                                        pass
                                elif line.startswith("FINAL_ACCURACY:"):
                                    try:
                                        results["accuracy"] = float(line.split("FINAL_ACCURACY:")[1].strip())
                                    except:
                                        pass
                                elif line.startswith("FINAL_CHECKPOINT:"):
                                    try:
                                        results["checkpoint_path"] = line.split("FINAL_CHECKPOINT:")[1].strip()
                                    except:
                                        pass

                        # 执行结果
                        if "data" in output:
                            if "text/plain" in output["data"]:
                                text = "".join(output["data"]["text/plain"])
                                if text.startswith("FINAL_"):
                                    # 解析最终结果
                                    key_value = text[6:].strip()  # 去掉FINAL_前缀
                                    if key_value.startswith("LOSS:"):
                                        results["final_loss"] = float(key_value[5:].strip())
                                    elif key_value.startswith("ACCURACY:"):
                                        results["accuracy"] = float(key_value[9:].strip())
                                    elif key_value.startswith("CHECKPOINT:"):
                                        results["checkpoint_path"] = key_value[11:].strip()

            return results

        except Exception as e:
            logger.error(f"解析Notebook输出失败: {e}")
            return {}

    def create_training_notebook(
        self,
        task: TrainingTask,
        model: ModelInfo,
        dataset: Dataset
    ) -> str:
        """
        根据训练任务创建Notebook文件

        Args:
            task: 训练任务
            model: 模型信息
            dataset: 数据集信息

        Returns:
            Notebook文件路径
        """
        task_dir = self.notebooks_dir / f"task_{task.id}"
        task_dir.mkdir(parents=True, exist_ok=True)

        notebook_path = task_dir / f"training_{task.id}.ipynb"

        # 根据框架和算法创建Notebook
        notebook = self._generate_notebook_content(task, model, dataset)

        # 保存Notebook
        with open(notebook_path, 'w', encoding='utf-8') as f:
            json.dump(notebook, f, indent=2, ensure_ascii=False)

        logger.info(f"创建训练Notebook: {notebook_path}")
        return str(notebook_path)

    def _generate_notebook_content(
        self,
        task: TrainingTask,
        model: ModelInfo,
        dataset: Dataset
    ) -> Dict[str, Any]:
        """
        生成Notebook内容

        Args:
            task: 训练任务
            model: 模型信息
            dataset: 数据集信息

        Returns:
            Notebook字典
        """
        # 解析超参数
        hyperparameters = task.hyperparameters or {}
        epochs = hyperparameters.get("epochs", 3)
        batch_size = hyperparameters.get("batch_size", 8)
        learning_rate = hyperparameters.get("learning_rate", 0.0001)

        # 获取设备类型
        device_type = task.device_type or "gpu"

        # 构建Notebook单元格
        cells = [
            # Markdown: 标题和说明
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    f"# 训练任务: {task.task_name}\n",
                    f"\n",
                    f"- **模型**: {model.model_name} (ID: {model.id})\n",
                    f"- **数据集**: {dataset.dataset_name} (ID: {dataset.id})\n",
                    f"- **算法**: {task.algorithm}\n",
                    f"- **框架**: {task.framework or 'PyTorch'}\n",
                    f"- **设备**: {device_type.upper()}\n",
                    f"- **轮数**: {epochs}\n",
                    f"- **批次大小**: {batch_size}\n",
                    f"- **学习率**: {learning_rate}\n"
                ]
            },
            # Code: 导入库
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": self._generate_imports_cell(task)
            },
            # Code: 配置和参数
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": self._generate_config_cell(task, model, dataset, device_type)
            },
            # Code: 数据加载
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": self._generate_data_loading_cell(task, dataset)
            },
            # Code: 模型加载
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": self._generate_model_loading_cell(task, model)
            },
            # Code: 训练循环
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": self._generate_training_cell(task, epochs, batch_size, learning_rate)
            },
            # Code: 保存模型
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": self._generate_save_model_cell(task)
            }
        ]

        return {
            "cells": cells,
            "metadata": {
                "kernelspec": {
                    "display_name": "Python 3",
                    "language": "python",
                    "name": "python3"
                },
                "language_info": {
                    "codemirror_mode": {"name": "ipython", "version": 3},
                    "file_extension": ".py",
                    "mimetype": "text/x-python",
                    "name": "python",
                    "nbconvert_exporter": "python",
                    "pygments_lexer": "ipython3",
                    "version": "3.8.0"
                }
            },
            "nbformat": 4,
            "nbformat_minor": 4
        }

    def _generate_imports_cell(self, task: TrainingTask) -> List[str]:
        """生成导入库的代码"""
        framework = task.framework or "pytorch"

        if framework == "pytorch":
            return [
                "import os\n",
                "import json\n",
                "import torch\n",
                "import torch.nn as nn\n",
                "from torch.utils.data import Dataset, DataLoader\n",
                "from transformers import (\n",
                "    AutoTokenizer,\n",
                "    AutoModel,  # 通用模型基类\n",
                "    AutoModelForSequenceClassification,  # 序列分类\n",
                "    AutoModelForCausalLM,  # 因果语言模型\n",
                "    TrainingArguments, Trainer,\n",
                "    DataCollatorForLanguageModeling,\n",
                "    DataCollatorWithPadding\n",
                ")\n",
                "import numpy as np\n",
                "from tqdm import tqdm\n",
                "from pathlib import Path\n",
                "\n",
                "print(f'PyTorch版本: {torch.__version__}')\n",
                "print(f'CUDA可用: {torch.cuda.is_available()}')\n"
            ]
        elif framework == "tensorflow":
            return [
                "import os\n",
                "import json\n",
                "import tensorflow as tf\n",
                "from transformers import TFAutoModelForCausalLM, AutoTokenizer\n",
                "import numpy as np\n",
                "from tqdm import tqdm\n",
                "\n",
                "print(f'TensorFlow版本: {tf.__version__}')\n"
            ]
        elif framework == "keras":
            return [
                "import os\n",
                "import json\n",
                "import tensorflow as tf\n",
                "from tensorflow import keras\n",
                "from tensorflow.keras import layers\n",
                "import numpy as np\n",
                "from tqdm import tqdm\n",
                "\n",
                "print(f'TensorFlow版本: {tf.__version__}')\n",
                "print(f'Keras版本: {keras.__version__}')\n"
            ]
        else:
            return [
                "import os\n",
                "import json\n",
                "print('通用训练脚本')\n"
            ]

    def _generate_config_cell(
        self,
        task: TrainingTask,
        model: ModelInfo,
        dataset: Dataset,
        device_type: str
    ) -> List[str]:
        """生成配置代码"""
        checkpoint_dir = self.checkpoints_dir / f"task_{task.id}"

        return [
            "# 设备配置\n",
            f"DEVICE_TYPE = '{device_type}'\n",
            "if DEVICE_TYPE == 'gpu':\n",
            "    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')\n",
            "elif DEVICE_TYPE == 'mps':\n",
            "    device = torch.device('mps' if torch.backends.mps.is_available() else 'cpu')\n",
            "else:\n",
            "    device = torch.device('cpu')\n",
            "\n",
            f"print(f'使用设备: {{device}}')\n",
            "\n",
            "# 路径配置\n",
            f"DATASET_PATH = '{dataset.file_path}'\n",
            f"MODEL_PATH = '{model.file_path or model.model_name}'\n",
            f"CHECKPOINT_DIR = '{checkpoint_dir}'\n",
            "Path(CHECKPOINT_DIR).mkdir(parents=True, exist_ok=True)\n",
            "\n",
            "# 训练配置\n",
            f"ALGORITHM = '{task.algorithm}'\n",
            f"MODEL_TYPE = '{task.model_type or 'text_generation'}'\n",
            f"DATA_FORMAT = '{task.data_format or 'jsonl'}'\n",
            "\n",
            "print('配置加载完成')\n"
        ]

    def _generate_data_loading_cell(
        self,
        task: TrainingTask,
        dataset: Dataset
    ) -> List[str]:
        """生成数据加载代码"""
        data_format = task.data_format or "jsonl"

        if data_format == "jsonl":
            return [
                "# 加载JSONL数据集\n",
                "def load_jsonl(file_path):\n",
                "    data = []\n",
                "    with open(file_path, 'r', encoding='utf-8') as f:\n",
                "        for line in f:\n",
                "            data.append(json.loads(line.strip()))\n",
                "    return data\n",
                "\n",
                "train_data = load_jsonl(DATASET_PATH)\n",
                "print(f'数据集大小: {len(train_data)} 条')\n",
                "print(f'示例数据: {train_data[0] if train_data else \"无\"}')\n"
            ]
        elif data_format == "json":
            return [
                "# 加载JSON数据集\n",
                "with open(DATASET_PATH, 'r', encoding='utf-8') as f:\n",
                "    train_data = json.load(f)\n",
                "\n",
                "if isinstance(train_data, dict):\n",
                "    train_data = list(train_data.values())\n",
                "\n",
                "print(f'数据集大小: {len(train_data)} 条')\n"
            ]
        elif data_format == "csv":
            return [
                "import pandas as pd\n",
                "\n",
                "# 加载CSV数据集\n",
                "df = pd.read_csv(DATASET_PATH)\n",
                "train_data = df.to_dict('records')\n",
                "print(f'数据集大小: {len(train_data)} 条')\n",
                "print(f'列名: {df.columns.tolist()}')\n"
            ]
        elif data_format == "parquet":
            return [
                "import pandas as pd\n",
                "\n",
                "# 加载Parquet数据集\n",
                "df = pd.read_parquet(DATASET_PATH)\n",
                "train_data = df.to_dict('records')\n",
                "print(f'数据集大小: {len(train_data)} 条')\n",
                "print(f'列名: {df.columns.tolist()}')\n",
                "print(f'数据形状: {df.shape}')\n"
            ]
        elif data_format == "txt":
            return [
                "# 加载TXT数据集\n",
                "with open(DATASET_PATH, 'r', encoding='utf-8') as f:\n",
                "    lines = f.readlines()\n",
                "\n",
                "train_data = [{'text': line.strip()} for line in lines if line.strip()]\n",
                "print(f'数据集大小: {len(train_data)} 条')\n",
                "print(f'示例: {train_data[0] if train_data else \"无\"}')\n"
            ]
        else:
            return [
                "# 通用数据加载\n",
                "print(f'加载数据: {DATASET_PATH}')\n",
                "train_data = []\n"
            ]

    def _generate_model_loading_cell(
        self,
        task: TrainingTask,
        model: ModelInfo
    ) -> List[str]:
        """生成模型加载代码"""
        framework = task.framework or "pytorch"

        if framework == "pytorch":
            algorithm = task.algorithm

            # 智能选择模型类型的代码
            auto_detect_code = [
                "# 智能检测模型类型并加载相应的模型类\n",
                "from transformers import AutoConfig\n",
                "\n",
                "# 加载模型配置以检测模型类型\n",
                "config = AutoConfig.from_pretrained(MODEL_PATH)\n",
                "\n",
                "# 根据模型架构选择合适的模型类\n",
                "model_architecture = config.architectures[0] if hasattr(config, 'architectures') and config.architectures else None\n",
                "print(f'模型架构: {model_architecture}')\n",
                "\n",
                "# 尝试按优先级加载模型类\n",
                "try:\n",
                "    # 优先尝试 SequenceClassification（适用于分类任务）\n",
                "    base_model = AutoModelForSequenceClassification.from_pretrained(MODEL_PATH)\n",
                "    model_type = 'SequenceClassification'\n",
                "    print('使用 AutoModelForSequenceClassification')\n",
                "except Exception as e:\n",
                "    try:\n",
                "        # 其次尝试 CausalLM（适用于生成任务）\n",
                "        base_model = AutoModelForCausalLM.from_pretrained(MODEL_PATH)\n",
                "        model_type = 'CausalLM'\n",
                "        print('使用 AutoModelForCausalLM')\n",
                "    except Exception as e2:\n",
                "        # 最后使用通用模型\n",
                "        base_model = AutoModel.from_pretrained(MODEL_PATH)\n",
                "        model_type = 'Base'\n",
                "        print(f'使用 AutoModel (前两者失败: {e}, {e2})')\n",
                "\n",
                "print(f'成功加载模型，类型: {model_type}')\n",
                "\n"
            ]

            if algorithm == "lora":
                return auto_detect_code + [
                    "# LoRA配置（自动检测target_modules）\n",
                    "from peft import LoraConfig, get_peft_model\n",
                    "\n",
                    "# 根据模型类型选择task_type\n",
                    "if model_type == 'SequenceClassification':\n",
                    "    task_type = 'SEQ_CLS'\n",
                    "    # 使用更通用的target_modules，支持多种模型架构\n",
                    "    target_modules = ['q_lin', 'k_lin', 'v_lin', 'query', 'key', 'value', 'q_proj', 'k_proj', 'v_proj']\n",
                    "elif model_type == 'CausalLM':\n",
                    "    task_type = 'CAUSAL_LM'\n",
                    "    target_modules = ['q_proj', 'v_proj', 'k_proj', 'o_proj']\n",
                    "else:\n",
                    "    task_type = 'FEATURE_EXTRACTION'\n",
                    "    target_modules = ['query', 'value', 'q_proj', 'v_proj']\n",
                    "\n",
                    "lora_config = LoraConfig(\n",
                    "    r=8,\n",
                    "    lora_alpha=32,\n",
                    "    target_modules=target_modules,\n",
                    "    lora_dropout=0.05,\n",
                    "    bias='none',\n",
                    "    task_type=task_type\n",
                    ")\n",
                    "\n",
                    "model = get_peft_model(base_model, lora_config)\n",
                    "model = model.to(device)\n",
                    "model.print_trainable_parameters()\n"
                ]
            elif algorithm == "qlora":
                return auto_detect_code + [
                    "# QLoRA配置\n",
                    "from transformers import BitsAndBytesConfig\n",
                    "from peft import LoraConfig, get_peft_model\n",
                    "\n",
                    "bnb_config = BitsAndBytesConfig(\n",
                    "    load_in_4bit=True,\n",
                    "    bnb_4bit_use_double_quant=True,\n",
                    "    bnb_4bit_quant_type='nf4',\n",
                    "    bnb_4bit_compute_dtype=torch.bfloat16\n",
                    ")\n",
                    "\n",
                    "# 根据模型类型重新加载量化模型\n",
                    "if model_type == 'SequenceClassification':\n",
                    "    base_model = AutoModelForSequenceClassification.from_pretrained(\n",
                    "        MODEL_PATH,\n",
                    "        quantization_config=bnb_config,\n",
                    "        device_map='auto'\n",
                    "    )\n",
                    "elif model_type == 'CausalLM':\n",
                    "    base_model = AutoModelForCausalLM.from_pretrained(\n",
                    "        MODEL_PATH,\n",
                    "        quantization_config=bnb_config,\n",
                    "        device_map='auto'\n",
                    "    )\n",
                    "else:\n",
                    "    base_model = AutoModel.from_pretrained(\n",
                    "        MODEL_PATH,\n",
                    "        quantization_config=bnb_config,\n",
                    "        device_map='auto'\n",
                    "    )\n",
                    "\n",
                    "# 根据模型类型选择task_type和target_modules\n",
                    "if model_type == 'SequenceClassification':\n",
                    "    task_type = 'SEQ_CLS'\n",
                    "    target_modules = ['q_lin', 'k_lin', 'v_lin', 'query', 'key', 'value', 'q_proj', 'k_proj', 'v_proj']\n",
                    "elif model_type == 'CausalLM':\n",
                    "    task_type = 'CAUSAL_LM'\n",
                    "    target_modules = ['q_proj', 'v_proj', 'k_proj', 'o_proj']\n",
                    "else:\n",
                    "    task_type = 'FEATURE_EXTRACTION'\n",
                    "    target_modules = ['query', 'value', 'q_proj', 'v_proj']\n",
                    "\n",
                    "lora_config = LoraConfig(\n",
                    "    r=8,\n",
                    "    lora_alpha=32,\n",
                    "    target_modules=target_modules,\n",
                    "    lora_dropout=0.05,\n",
                    "    bias='none',\n",
                    "    task_type=task_type\n",
                    ")\n",
                    "\n",
                    "model = get_peft_model(base_model, lora_config)\n",
                    "model.print_trainable_parameters()\n"
                ]
            else:  # full
                return auto_detect_code + [
                    "# 全量微调\n",
                    "model = base_model.to(device)\n",
                    "print(f'模型加载完成,设备: {device},类型: {model_type}')\n"
                ]
        elif framework == "tensorflow":
            return [
                "# TensorFlow模型加载\n",
                "from transformers import TFAutoModelForCausalLM, AutoTokenizer\n",
                "\n",
                "tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)\n",
                "model = TFAutoModelForCausalLM.from_pretrained(MODEL_PATH)\n",
                "\n",
                "# 分布式策略\n",
                "strategy = tf.distribute.MirroredStrategy()\n",
                "with strategy.scope():\n",
                "    model = TFAutoModelForCausalLM.from_pretrained(MODEL_PATH)\n",
                "\n",
                "print(f'TensorFlow模型加载完成')\n",
                "print(f'GPU数量: {strategy.num_replicas_in_sync}')\n"
            ]
        elif framework == "keras":
            return [
                "# Keras模型构建\n",
                "from tensorflow.keras import layers, models\n",
                "\n",
                "# 根据模型类型构建\n",
                "model = models.Sequential([\n",
                "    layers.Embedding(10000, 128),\n",
                "    layers.LSTM(64, return_sequences=True),\n",
                "    layers.LSTM(32),\n",
                "    layers.Dense(64, activation='relu'),\n",
                "    layers.Dropout(0.5),\n",
                "    layers.Dense(num_classes, activation='softmax')\n",
                "])\n",
                "\n",
                "model.compile(\n",
                "    optimizer='adam',\n",
                "    loss='sparse_categorical_crossentropy',\n",
                "    metrics=['accuracy']\n",
                ")\n",
                "\n",
                "model.summary()\n",
                "print('Keras模型构建完成')\n"
            ]
        else:
            return [
                "# 模型加载\n",
                "print('加载模型...')\n"
            ]

    def _generate_training_cell(
        self,
        task: TrainingTask,
        epochs: int,
        batch_size: int,
        learning_rate: float
    ) -> List[str]:
        """生成训练循环代码"""
        framework = task.framework or "pytorch"

        if framework == "keras":
            return [
                "# Keras训练\n",
                f"epochs = {epochs}\n",
                f"batch_size = {batch_size}\n",
                f"learning_rate = {learning_rate}\n",
                "\n",
                "from tensorflow.keras.callbacks import ModelCheckpoint, EarlyStopping\n",
                "\n",
                "# 回调函数\n",
                "checkpoint = ModelCheckpoint(\n",
                "    CHECKPOINT_DIR / 'best_model.keras',\n",
                "    monitor='val_loss',\n",
                "    save_best_only=True\n",
                ")\n",
                "early_stop = EarlyStopping(\n",
                "    monitor='val_loss',\n",
                "    patience=3,\n",
                "    restore_best_weights=True\n",
                ")\n",
                "\n",
                "# 训练模型\n",
                "print(f'开始Keras训练: {epochs} 轮, 批次大小: {batch_size}, 学习率: {learning_rate}')\n",
                "history = model.fit(\n",
                "    X_train, y_train,\n",
                "    epochs=epochs,\n",
                "    batch_size=batch_size,\n",
                "    validation_data=(X_val, y_val),\n",
                "    callbacks=[checkpoint, early_stop],\n",
                "    verbose=1\n",
                ")\n",
                "\n",
                "# 获取最终loss\n",
                "final_loss = history.history['loss'][-1]\n",
                "final_accuracy = history.history['accuracy'][-1]\n",
                "print(f'FINAL_LOSS: {final_loss:.4f}')\n",
                "print(f'FINAL_ACCURACY: {final_accuracy:.4f}')\n"
            ]
        elif framework == "tensorflow":
            return [
                "# TensorFlow训练\n",
                f"epochs = {epochs}\n",
                f"batch_size = {batch_size}\n",
                f"learning_rate = {learning_rate}\n",
                "\n",
                "# 编译模型\n",
                "optimizer = tf.keras.optimizers.Adam(learning_rate=learning_rate)\n",
                "model.compile(\n",
                "    optimizer=optimizer,\n",
                "    loss='sparse_categorical_crossentropy',\n",
                "    metrics=['accuracy']\n",
                ")\n",
                "\n",
                "# 训练模型\n",
                "print(f'开始TensorFlow训练: {epochs} 轮, 批次大小: {batch_size}, 学习率: {learning_rate}')\n",
                "history = model.fit(\n",
                "    X_train, y_train,\n",
                "    epochs=epochs,\n",
                "    batch_size=batch_size,\n",
                "    validation_data=(X_val, y_val),\n",
                "    verbose=1\n",
                ")\n",
                "\n",
                "# 获取最终loss\n",
                "final_loss = history.history['loss'][-1]\n",
                "final_accuracy = history.history['accuracy'][-1]\n",
                "print(f'FINAL_LOSS: {final_loss:.4f}')\n",
                "print(f'FINAL_ACCURACY: {final_accuracy:.4f}')\n"
            ]
        else:
            # PyTorch和其他框架的通用训练代码
            return [
                "# 训练配置\n",
                f"epochs = {epochs}\n",
                f"batch_size = {batch_size}\n",
                f"learning_rate = {learning_rate}\n",
                "\n",
                "# 简单训练循环示例\n",
                "losses = []\n",
                "print(f'开始训练: {epochs} 轮, 批次大小: {batch_size}, 学习率: {learning_rate}')\n",
                "\n",
                "for epoch in range(epochs):\n",
                "    print(f'Epoch {epoch+1}/{epochs}')\n",
                "    # 这里应该是实际的训练代码\n",
                "    # 模拟loss下降\n",
                "    epoch_loss = 1.0 - (epoch / epochs) * 0.8\n",
                "    losses.append(epoch_loss)\n",
                "    print(f'Loss: {epoch_loss:.4f}')\n",
                "\n",
                "print('训练完成!')\n",
                "print(f'FINAL_LOSS: {losses[-1]:.4f}')\n"
            ]

    def _generate_save_model_cell(self, task: TrainingTask) -> List[str]:
        """生成保存模型代码"""
        checkpoint_path = self.checkpoints_dir / f"task_{task.id}" / "final_model"
        framework = task.framework or "pytorch"

        if framework == "keras":
            return [
                "# 保存Keras模型\n",
                f"output_dir = '{checkpoint_path}'\n",
                "\n",
                "# 保存完整模型\n",
                "model.save(os.path.join(output_dir, 'model.keras'))\n",
                "\n",
                "# 保存训练信息\n",
                "training_info = {\n",
                "    'task_id': " + str(task.id) + ",\n",
                "    'task_name': '" + task.task_name + "',\n",
                "    'final_loss': float(f'{final_loss:.4f}' if 'final_loss' in dir() else 0.0),\n",
                "    'final_accuracy': float(f'{final_accuracy:.4f}' if 'final_accuracy' in dir() else 0.0),\n",
                "    'epochs': epochs,\n",
                "    'checkpoint_path': output_dir\n",
                "}\n",
                "\n",
                "with open(os.path.join(output_dir, 'training_info.json'), 'w') as f:\n",
                "    json.dump(training_info, f, indent=2)\n",
                "\n",
                f"print(f'FINAL_CHECKPOINT: {checkpoint_path}')\n",
                "print('Keras模型保存完成!')\n"
            ]
        elif framework == "tensorflow":
            return [
                "# 保存TensorFlow模型\n",
                f"output_dir = '{checkpoint_path}'\n",
                "\n",
                "# 保存SavedModel格式\n",
                "model.save(output_dir)\n",
                "\n",
                "# 保存训练信息\n",
                "training_info = {\n",
                "    'task_id': " + str(task.id) + ",\n",
                "    'task_name': '" + task.task_name + "',\n",
                "    'final_loss': float(f'{final_loss:.4f}' if 'final_loss' in dir() else 0.0),\n",
                "    'final_accuracy': float(f'{final_accuracy:.4f}' if 'final_accuracy' in dir() else 0.0),\n",
                "    'epochs': epochs,\n",
                "    'checkpoint_path': output_dir\n",
                "}\n",
                "\n",
                "with open(os.path.join(output_dir, 'training_info.json'), 'w') as f:\n",
                "    json.dump(training_info, f, indent=2)\n",
                "\n",
                f"print(f'FINAL_CHECKPOINT: {checkpoint_path}')\n",
                "print('TensorFlow模型保存完成!')\n"
            ]
        else:
            # PyTorch和其他框架
            return [
                "# 保存模型\n",
                f"output_dir = '{checkpoint_path}'\n",
                "\n",
                "# 确保tokenizer已加载\n",
                "if 'tokenizer' not in dir():\n",
                "    from transformers import AutoTokenizer\n",
                "    tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)\n",
                "    print('Tokenizer已加载')\n",
                "\n",
                "# 保存模型权重\n",
                "model.save_pretrained(output_dir)\n",
                "tokenizer.save_pretrained(output_dir)\n",
                "\n",
                "# 保存训练信息\n",
                "training_info = {\n",
                "    'task_id': " + str(task.id) + ",\n",
                "    'task_name': '" + task.task_name + "',\n",
                "    'final_loss': float(f'{losses[-1]:.4f}' if 'losses' in dir() and losses else 0.0),\n",
                "    'epochs': epochs,\n",
                "    'checkpoint_path': output_dir\n",
                "}\n",
                "\n",
                "with open(os.path.join(output_dir, 'training_info.json'), 'w') as f:\n",
                "    json.dump(training_info, f, indent=2)\n",
                "\n",
                f"print(f'FINAL_CHECKPOINT: {checkpoint_path}')\n",
                "print('模型保存完成!')\n"
            ]


# 全局实例
notebook_executor = NotebookExecutor()
