from typing import Type, Dict, Any

from pydantic import BaseModel, Field

from crewai.tools import BaseTool
import mysql.connector
import os



class Tool_save_to_db_input(BaseModel):
    """Input untuk Tool_save_to_db."""

    helmet_data: Dict[str, Any] = Field(..., description="data dari tool_helmet_detection")


class Tool_save_to_db(BaseTool):
    name: str = "tool_save_to_db"
    description: str = "tools untuk save ke db"
    args_schema: Type[BaseModel] = Tool_save_to_db_input

    def _run(self, helmet_data: Dict[str, Any]) -> str:
        password = os.getenv('PASSWORD_DB')
        database = os.getenv('DATABASE')
        try:
            connec = mysql.connector.connect(
                host = "127.0.0.1",
                user = "root",
                password = password,
                database = database,
            )
            cursor = connec.cursor()
            # if (head > 0):
            detil = f"{helmet_data.get("head")} head, {helmet_data.get("helmet")} helmet, {helmet_data.get("person")} person"
            # detil = "tes"
            query = "INSERT INTO helmet_report (report_result, report_detected) VALUES (%s, %s)"
            cursor.execute(query, (detil, int(helmet_data.get("head"))))
            connec.commit()
            cursor.close()
            connec.close()
            return {"stored to db"}
            # else:
        except mysql.connector.error as err:
            return (err)
            raise(Exception(err))
