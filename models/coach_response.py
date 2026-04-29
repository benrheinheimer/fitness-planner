from pydantic import BaseModel


class CoachResponse(BaseModel):
    answer: str
    follow_up_suggestions: list[str]
