from tasks.celery_app import celery_app
from src.pelatihanindoprima.crews.content_crew.content_crew import ContentCrew
from src.pelatihanindoprima.crews.analisator.analisator import Analisator
from src.pelatihanindoprima.crews.file_anlyzer.file_anlyzer import FileAnlyzer
from src.pelatihanindoprima.crews.crew_anomali.crew_anomali import CrewAnomali
from src.pelatihanindoprima.crews.crew_deteksi_helmet.crew_deteksi_helmet import CrewDeteksiHelmet
import logging
import traceback
import json

logger = logging.getLogger(__name__)

@celery_app.task(bind=True, name="research")
def research(self, topic1:str, topic2:str):
    self.update_state(state='RUNNING', meta={'current':f'start job for{topic1}'})
    try:
        result = ContentCrew().crew().kickoff(inputs={"topic1":topic1, "topic2":topic2})
        return str(result)
    except Exception as e:
        logger.error(f"Task failed with error: {e}\n{traceback.format_exc()}")
        raise

@celery_app.task(bind=True, name="market_research")
def market_research(self, topic:str, year:str, location:str):
    self.update_state(state='RUNNING', meta={'current':f'start job for{topic}'})
    try:
        result = Analisator().crew().kickoff(inputs={"topic": topic, "year":year, "location": location})
        return (result.raw)
    except Exception as e:
        logger.error(f"Task failed with error: {e}\n{traceback.format_exc()}")
        raise

@celery_app.task(bind=True, name="file-txt-anaylzer")
def file_txt_analyzer(self, file:str):
    self.update_state(state='RUNNING', meta={'current':f'start job for {file}'})
    try:
        result = FileAnlyzer().crew().kickoff(inputs={"file": file})
        return result.json_dict
    except Exception as e:
        logger.error(f"task failed with error: {e}\n{traceback.format_exc()}")

@celery_app.task(bind=True, name="deteksi-anomali-excel")
def deteksi_anomali_excel(self, file:str):
    self.update_state(state='RUNNING', meta={'current':f'start job for {file}'})
    try:
        result = CrewAnomali().crew().kickoff(inputs={"file": file})
        return str(result)
    except Exception as e:
        logger.error(f"task failed with error: {e}\n{traceback.format_exc()}")

@celery_app.task(bind=True, name="deteksi-helmet")
def deteksi_helmet(self, image:str):
    self.update_state(state='RUNNING', meta={'current':f'start job for {image}'})
    try:
        result = CrewDeteksiHelmet().crew().kickoff(inputs={"image":image})
        return str(result)
    except Exception as e:
        logger.error(f"task failed with error: {e}\n{traceback.format_exc()}")



