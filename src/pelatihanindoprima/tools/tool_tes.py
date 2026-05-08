from typing import Type

from pydantic import BaseModel, Field

from crewai.tools import BaseTool
import mysql.connector


class Tool_tes_input(BaseModel):
    """Input untuk Tool_save_to_db."""

    head: int = Field(..., description="data jumlah deteksi head")
    helmet: int = Field(..., description="data jumlah deteksi helmet")
    person: int = Field(..., description="data jumlah deteksi person")


class Tool_tes(BaseTool):
    name: str = "tool_save_to_db"
    description: str = "tools untuk save ke db"
    args_schema: Type[BaseModel] = Tool_tes_input

    def _run(self, head:int, person:int, helmet:int) -> str:
        try:
            connec = mysql.connector.connect(
                host = "127.0.0.1",
                user = "root",
                password = "root",
                database = "indoprima",
            )
            cursor = connec.cursor()
            # if (head > 0):
                # detil = f"{head} head, {helmet} helmet, {person} person"
            detil = "tes"
            query = "INSERT INTO helmet_report (report_result, report_detected) VALUES (%s, %s)"
            cursor.execute(query, (detil, 1))
            connec.commit()
            cursor.close()
            connec.close()
            return {"stored to db"}
            # else:
            #     return {"everybody is in safety"}
        except mysql.connector.error as err:
            return (err)
            raise(Exception(err))
