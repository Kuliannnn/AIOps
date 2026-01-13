"""
独立推理服务器 - 为训练好的模型提供推理API

这是一个独立的FastAPI应用，可以通过deployment_executor启动
支持MPS GPU加速推理
"""
import os
import logging
import asyncio
import torch
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from transformers import AutoTokenizer, AutoModelForCausalLM
from contextlib import asynccontextmanager

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 全局变量
model = None
tokenizer = None
device = None
model_path = None


class InferenceRequest(BaseModel):
    """推理请求"""
    texts: List[str]
    max_length: Optional[int] = 128
    num_return_sequences: Optional[int] = 1


class InferenceResponse(BaseModel):
    """推理响应"""
    predictions: List[str]
    model_path: str
    device: str
    processing_time: float


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    global model, tokenizer, device, model_path

    # 启动时加载模型
    model_path = os.getenv("MODEL_PATH", "./models/default")
    logger.info(f"🚀 启动推理服务器，加载模型: {model_path}")

    # 检测设备
    if torch.backends.mps.is_available():
        device = torch.device("mps")
        logger.info("✅ 使用Apple Silicon GPU加速")
    elif torch.cuda.is_available():
        device = torch.device("cuda")
        logger.info("✅ 使用NVIDIA CUDA加速")
    else:
        device = torch.device("cpu")
        logger.info("ℹ️ 使用CPU推理")

    try:
        # 加载模型和tokenizer
        tokenizer = AutoTokenizer.from_pretrained(model_path)
        model = AutoModelForCausalLM.from_pretrained(model_path)
        model.to(device)
        model.eval()

        logger.info(f"✅ 模型加载成功，设备: {device}")

    except Exception as e:
        logger.error(f"❌ 模型加载失败: {e}")
        raise

    yield

    # 关闭时清理
    logger.info("🛑 关闭推理服务器")
    del model
    del tokenizer
    if torch.backends.mps.is_available():
        torch.mps.empty_cache()


# 创建FastAPI应用
app = FastAPI(
    title="模型推理服务",
    description="为训练好的模型提供推理API",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/")
async def root():
    """健康检查"""
    return {
        "status": "running",
        "model_path": model_path,
        "device": str(device),
        "service": "inference"
    }


@app.get("/health")
async def health():
    """健康检查端点"""
    return {
        "status": "healthy",
        "model_loaded": model is not None,
        "device": str(device)
    }


@app.post("/predict", response_model=InferenceResponse)
async def predict(request: InferenceRequest):
    """执行推理"""
    import time
    start_time = time.time()

    try:
        if model is None or tokenizer is None:
            raise HTTPException(status_code=503, detail="模型未加载")

        predictions = []

        for text in request.texts:
            # Tokenization
            inputs = tokenizer(
                text,
                return_tensors="pt",
                max_length=request.max_length,
                truncation=True,
                padding=True
            )

            # 移动到设备
            inputs = {k: v.to(device) for k, v in inputs.items()}

            # 推理
            with torch.no_grad():
                outputs = model.generate(
                    **inputs,
                    max_length=request.max_length,
                    num_return_sequences=request.num_return_sequences,
                    do_sample=False  # 使用贪婪解码
                )

            # 解码
            for output in outputs:
                prediction = tokenizer.decode(output, skip_special_tokens=True)
                predictions.append(prediction)

        processing_time = time.time() - start_time

        logger.info(f"✅ 推理完成: {len(request.texts)}条输入，{processing_time:.2f}秒")

        return InferenceResponse(
            predictions=predictions,
            model_path=model_path,
            device=str(device),
            processing_time=processing_time
        )

    except Exception as e:
        logger.error(f"❌ 推理失败: {e}")
        raise HTTPException(status_code=500, detail=f"推理失败: {str(e)}")


@app.post("/embeddings")
async def get_embeddings(texts: List[str]):
    """获取文本嵌入向量"""
    try:
        if model is None or tokenizer is None:
            raise HTTPException(status_code=503, detail="模型未加载")

        embeddings = []

        for text in texts:
            # Tokenization
            inputs = tokenizer(
                text,
                return_tensors="pt",
                truncation=True,
                padding=True
            )

            # 移动到设备
            inputs = {k: v.to(device) for k, v in inputs.items()}

            # 获取嵌入
            with torch.no_grad():
                outputs = model(**inputs, output_hidden_states=True)
                # 使用最后一层的隐藏状态作为嵌入
                last_hidden_state = outputs.hidden_states[-1]
                # 平均池化
                embedding = last_hidden_state.mean(dim=1).squeeze().cpu().numpy()
                embeddings.append(embedding.tolist())

        logger.info(f"✅ 生成嵌入: {len(texts)}条")

        return {
            "embeddings": embeddings,
            "dimension": len(embeddings[0]) if embeddings else 0
        }

    except Exception as e:
        logger.error(f"❌ 生成嵌入失败: {e}")
        raise HTTPException(status_code=500, detail=f"生成嵌入失败: {str(e)}")


def main():
    """主函数"""
    import uvicorn

    port = int(os.getenv("INFERENCE_PORT", 8001))
    host = os.getenv("INFERENCE_HOST", "0.0.0.0")

    logger.info(f"🚀 启动推理服务器: http://{host}:{port}")

    uvicorn.run(
        app,
        host=host,
        port=port,
        log_level="info"
    )


if __name__ == "__main__":
    main()
