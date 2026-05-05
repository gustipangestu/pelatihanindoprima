from fastapi import FastAPI, UploadFile, File, BackgroundTasks, HTTPException, Response, Request
import os
import uuid
from http import HTTPStatus
from pydantic import BaseModel
import tasks.celery_task as celeryTask
from tasks.celery_app import celery_app
from celery.result import AsyncResult
import json

TEXT_FOLDER = "files_text"
EXCEL_FOLDER = "files_excel"

os.makedirs(TEXT_FOLDER, exist_ok=True)
os.makedirs(EXCEL_FOLDER, exist_ok=True)

class ResearchInput(BaseModel):
    topic: str
    
class MarketAnalyzeInput(BaseModel):
    topic: str
    location: str
    year: str

class TaskStatus(BaseModel):
    task_id: str
    status: str
    result: dict | str | None = None
    error: str | None = None

app = FastAPI()
@app.post("/tes")
async def tes():
    return {"message":"halo dunia"}

@app.post("/research")
async def research(researchInput: ResearchInput):
    task = celeryTask.research.delay(researchInput.topic)
    return {"task_id": task.id}

@app.post("/market-analyze")
async def market_analyze(marketAnalyzeInput: MarketAnalyzeInput):
    task = celeryTask.market_research.delay(marketAnalyzeInput.topic, marketAnalyzeInput.year, marketAnalyzeInput.location)
    return {"task_id": task.id}

@app.post("/txt-analyzer")
async def txt_analyzer(file: UploadFile = File(...)):
    if file.content_type != "text/plain":
        raise HTTPException(status_code=400, detail="file must be TXT")
    
    file_extension = os.path.splitext(file.filename)[1] or ".txt"
    unique_name = f"{uuid.uuid4().hex}{file_extension}"
    file_loc = os.path.join(TEXT_FOLDER, unique_name)

    content = await file.read()
    with open(file_loc, "wb") as f:
        f.write(content)
    
    task = celeryTask.file_txt_analyzer.delay(file_loc)
    
    return {"task_id": task.id, "file_loc": file_loc}

@app.post("/excel-anomali")
async def txt_analyzer(file: UploadFile = File(...)):
    if file.content_type != "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet":
        raise HTTPException(status_code=400, detail="file must be excel")
    
    file_extension = os.path.splitext(file.filename)[1] or ".xlsx"
    unique_name = f"{uuid.uuid4().hex}{file_extension}"
    file_loc = os.path.join(TEXT_FOLDER, unique_name)

    content = await file.read()
    with open(file_loc, "wb") as f:
        f.write(content)
    
    task = celeryTask.deteksi_anomali_excel.delay(file_loc)
    
    return {"task_id": task.id, "file_loc": file_loc}


# ==========================================================================
@app.get("/status/{task_id}", response_model=TaskStatus)
async def get_status(task_id:str):
    task_result = AsyncResult(task_id, app=celery_app)

    response = {
        "task_id": task_id,
        "status": task_result.state,
        "result": None,
        "error": None,
    }

    if task_result.state == 'SUCCESS':
        if (isinstance(task_result.result, str)):
            try:
                response["result"] = json.loads(task_result.result)
            except Exception as e:
                response["result"] = task_result.result
        else:
            response["result"] = task_result.result
    elif task_result.state == 'FAILURE':
        response["error"] = str(task_result.info)

    return response
