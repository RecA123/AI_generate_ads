from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from data_store import list_hotspots, get_hotspot, refresh_sample_data, load_hotspots
from scheduler import start_scheduler
from generator import generate_marketing, set_modelscope_credentials

app = FastAPI(title="雅诗兰黛热点商业+社会价值平台 API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class GenRequest(BaseModel):
    hotspot_id: Optional[str]
    product: str
    productFeatures: Optional[str] = ""  # 添加产品特点字段
    platform: str
    model: Optional[str] = None  # 添加模型选择字段


@app.on_event("startup")
def startup_event():
    # load/create data
    load_hotspots()
    # start scheduler
    try:
        start_scheduler()
    except Exception as e:
        print("scheduler start failed:", e)
    # Set ModelScope credentials directly (provided explicitly)
    try:
        set_modelscope_credentials(
            key='ms-d36b24a6-f27e-4e0c-bef8-654d5e4b087e',
            base_url='https://api-inference.modelscope.cn/v1',
            model='deepseek-ai/DeepSeek-V3.2',
        )
        print('ModelScope credentials set from config')
    except Exception as e:
        print('Failed to set ModelScope credentials:', e)


@app.get("/api/hotspots")
def api_list_hotspots():
    return list_hotspots()


@app.get("/api/hotspots/{hid}")
def api_get_hotspot(hid: str):
    h = get_hotspot(hid)
    if not h:
        raise HTTPException(status_code=404, detail="hotspot not found")
    return h


@app.post("/api/generate")
def api_generate(req: GenRequest):
    hotspot = get_hotspot(req.hotspot_id) if req.hotspot_id else None
    # request structured output so we can expose reasoning and source
    res = generate_marketing(
        hotspot, 
        req.product,
        req.productFeatures,  # 传递产品特点参数
        req.platform, 
        model=req.model,  # 传递模型参数
        structured=True
    )
    # res expected to be dict with content/reasoning/source; keep backward compat by including 'generated'
    content = res.get('content') if isinstance(res, dict) else str(res)
    reasoning = res.get('reasoning') if isinstance(res, dict) else ''
    source = res.get('source') if isinstance(res, dict) else 'unknown'
    return {"generated": content, "reasoning": reasoning, "source": source}


@app.post('/api/refresh')
def api_refresh():
    try:
        items = refresh_sample_data()
        return {"ok": True, "count": len(items)}
    except Exception as e:
        return {"ok": False, "error": str(e)}