from datetime import datetime

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel


app = FastAPI()

russian_holidays = {
    "01-01": "Новый год",
    "01-07": "Рождество Христово",
    "02-23": "День защитника Отечества",
    "03-08": "Международный женский день",
    "05-01": "Праздник Весны и Труда",
    "05-09": "День Победы",
    "06-12": "День России",
    "11-04": "День народного единства",
    "12-31": "Канун Нового года",
}


class DateTimeRequest(BaseModel):
    currentDateTime: str


class WhatIsTodayResponse(BaseModel):
    message: str


@app.post("/what_is_today")
def what_is_today(request: DateTimeRequest) -> WhatIsTodayResponse:
    try:
        date = datetime.strptime(request.currentDateTime, "%Y-%m-%dT%H:%MZ")
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail="Некорректный формат даты. Используйте формат 'YYYY-MM-DDTHH:MMZ'.",
        ) from error

    return WhatIsTodayResponse(
        message=russian_holidays.get(
            date.strftime("%m-%d"), "Сегодня нет праздников в России."
        )
    )


@app.get("/ping")
def ping() -> str:
    return "PONG!"


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=16002)
