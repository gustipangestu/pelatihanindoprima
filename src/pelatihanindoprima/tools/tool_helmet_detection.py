from typing import Type, Dict, Any

from pydantic import BaseModel, Field

from crewai.tools import BaseTool
from ultralytics import YOLO


class Tool_helmet_detection_input(BaseModel):
    """Input schema for MyCustomTool."""

    gambar: str = Field(..., description="location file")


class Tool_helmet_detection(BaseTool):
    name: str = "Tool helmet detection"
    description: str = "tool untuk deteksi yang tidak pakai helmet"
    args_schema: Type[BaseModel] = Tool_helmet_detection_input

    modelYolo: YOLO = YOLO("src/pelatihanindoprima/tools/best.pt")

    def _run(self, gambar: str) -> Dict[str, Any]:
        # Implementation goes here
        result = self.modelYolo(gambar)
        detected_object = result[0].boxes.cls.tolist()
        class_names = result[0].names
        head = 0
        helmet = 0
        person = 0

        for hasil in detected_object:
            class_name = class_names[int(hasil)]
            if (class_name == "head"):
                head = head + 1
            elif (class_name == "helmet"):
                helmet = helmet + 1
            else:
                person = person + 1
        
        result_dict = {
            "head": head,
            "helmet": helmet,
            "person": person
        }




        return result_dict
