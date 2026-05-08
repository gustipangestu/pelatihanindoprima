from fastapi import FastAPI, UploadFile, File, BackgroundTasks, HTTPException, Response, Request
import os
import uuid
from http import HTTPStatus
from pydantic import BaseModel
import tasks.celery_task as celeryTask
from tasks.celery_app import celery_app
from celery.result import AsyncResult
import json
from telegram import Update, Bot
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters
from contextlib import asynccontextmanager

TEXT_FOLDER = "files_text"
EXCEL_FOLDER = "files_excel"
IMAGE_FOLDER = "files_image"

os.makedirs(TEXT_FOLDER, exist_ok=True)
os.makedirs(EXCEL_FOLDER, exist_ok=True)
os.makedirs(IMAGE_FOLDER, exist_ok=True)

TOKEN = "8761522927:AAHinrndMB6-xtdeC8meqNEvEHSqeXCnRZQ"
WEBHOOK_URL = os.getenv("WEBHOOK_URL", "https://spring-provides-baths-col.trycloudflare.com/webhook")

ptb = (
    Application.builder()
    .updater(None)
    .token(TOKEN)
    .read_timeout(7)
    .get_updates_read_timeout(42)
    .build()
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    lifecyle manager for PTB
    """
    await ptb.bot.set_webhook(WEBHOOK_URL)
    async with ptb:
        await ptb.start()
        yield
    await ptb.stop()

class ResearchInput(BaseModel):
    topic: str

class bot_ResearchInput(BaseModel):
    topic1: str
    topic2: str
    
class MarketAnalyzeInput(BaseModel):
    topic: str
    location: str
    year: str

class TaskStatus(BaseModel):
    task_id: str
    status: str
    result: dict | str | None = None
    error: str | None = None

app = FastAPI(lifespan=lifespan)

@app.post("/webhook")
async def telegram_webhook(request: Request):
    """
    broker
    """
    req_json = await request.json()
    update = Update.de_json(req_json, ptb.bot)
    await ptb.process_update(update)
    return Response(status_code=HTTPStatus.OK)

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    handler untuk command /start
    """
    await update.message.reply_text("starting... bot nya nyala!")

async def image_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    photo_size = update.message.photo[-1]
    file_id = photo_size.file_id
    file_unique_id = photo_size.file_unique_id
    width = photo_size.width
    height = photo_size.height
    file_size = photo_size.file_size

    reply_text = (
        f"<b>Recieved Image Data</b>\n"
        f"Dimension: {width}x{height}px\n"
        f"File size: {round(file_size / 1024, 2)}KB\n"

    )
    await update.message.reply_text(reply_text, parse_mode="HTML")

async def bot_research(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("*pesan salah*", parse_mode="Markdownv2")
        return
    all_args = " ".join(context.args)
    split = all_args.split(", ")

    input_data = bot_ResearchInput(topic1=split[0], topic2=split[1])
    task = celeryTask.research.delay(input_data.topic1, input_data.topic2)
    await update.message.chat.send_action(action="typing")
    await update.message.reply_text(f"task id: {task.id}")

async def bot_status(update: Update, context:ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("command tidak sesuai", parse_mode="MarkdownV2")
    task_result = AsyncResult(context.args[0], app=celery_app)
    response = {
        "task_id": context.args,
        "status": task_result.state,
        "result": None,
        "error": None,
    }
    if task_result.state == 'SUCCESS':
        response['result'] = task_result.result
    elif task_result.state == 'FAILURE':
        response['error'] = str(task_result.info)
    
    
    for cicil in split_long_message(response['result']):
        await update.message.chat.send_action(action="typing")
        await update.message.reply_text(f"{cicil}")

def split_long_message(text:str, max_len:int = 300):
    """
    split text into chunk(s)
    """
    parts = []
    while len(text) > max_len:
        split_at = text.rfind(' ', 0, max_len)
        if split_at == 1:
            split_at = max_len
        parts.append(text[:split_at])
        text = text[split_at:].lstrip()
    parts.append(text)
    return parts

ptb.add_handler(CommandHandler("start", start_command))
ptb.add_handler(MessageHandler(filters.PHOTO, image_handler))
ptb.add_handler(CommandHandler("research", bot_research))
ptb.add_handler(CommandHandler("cek", bot_status))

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

@app.post("/deteksi-helmet")
async def deteksi_helmet(file: UploadFile = File(...)):
    if file.content_type != "image/jpeg":
        raise HTTPException(status_code=400, detail="file must be excel")

    file_extension = os.path.splitext(file.filename)[1] or ".xlsx"
    unique_name = f"{uuid.uuid4().hex}{file_extension}"
    file_loc = os.path.join(IMAGE_FOLDER, unique_name)

    content = await file.read()
    with open(file_loc, "wb") as f:
        f.write(content)
    
    task = celeryTask.deteksi_helmet.delay(file_loc)
    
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
