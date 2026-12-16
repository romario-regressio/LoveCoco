from datetime import UTC, datetime, timedelta

from fastapi import FastAPI
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field


app = FastAPI()
FILETIME_EPOCH = datetime(1601, 1, 1, tzinfo=UTC)


class WorldClockResponse(BaseModel):
    model_config = ConfigDict(validate_by_name=True)

    id: str = Field(alias="$id")
    currentDateTime: str
    utcOffset: str
    isDayLightSavingsTime: bool
    dayOfTheWeek: str
    timeZoneName: str
    currentFileTime: int
    ordinalDate: str
    serviceResponse: None


@app.get("/ping")
def ping() -> str:
    return "PONG!"


@app.get("/fake/worldclockapi/api/json/utc/now")
def get_current_utc_time(at: AwareDatetime | None = None) -> WorldClockResponse:
    """Возвращает текущее время UTC или заданное для теста."""
    now = datetime.now(UTC) if at is None else at.astimezone(UTC)
    return WorldClockResponse(
        id="1",
        currentDateTime=now.strftime("%Y-%m-%dT%H:%MZ"),
        utcOffset="00:00:00",
        isDayLightSavingsTime=False,
        dayOfTheWeek=now.strftime("%A"),
        timeZoneName="UTC",
        currentFileTime=((now - FILETIME_EPOCH) // timedelta(microseconds=1)) * 10,
        ordinalDate=now.strftime("%Y-%j"),
        serviceResponse=None,
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=16001)
