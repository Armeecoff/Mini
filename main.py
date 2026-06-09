import os
import requests
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

app = FastAPI()

# URL вашего RAW-файла на GitHub (можно переопределить через переменные окружения)
GITHUB_RAW_URL = os.getenv(
    "GITHUB_RAW_URL",
    "https://raw.githubusercontent.com/igareck/vpn-configs-for-russia/main/Vless-Reality-White-Lists-Rus-Mobile.txt"
    "https://raw.githubusercontent.com/igareck/vpn-configs-for-russia/main/WHITE-CIDR-RU-checked.txt"    # Пример публичного листа с конфигами
    "https://raw.githubusercontent.com/igareck/vpn-configs-for-russia/main/WHITE-SNI-RU-all.txt"
)

# Шаблоны для HTML
templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse)
async def read_item(request: Request):
    configs = []
    error_message = None

    try:
        # Скачиваем конфиги с гитхаба
        response = requests.get(GITHUB_RAW_URL, timeout=10)
        if response.status_code == 200:
            # Разбиваем по строкам и убираем пустые
            raw_lines = response.text.splitlines()
            configs = [line.strip() for line in raw_lines if line.strip()]
        else:
            error_message = f"Ошибка GitHub: статус {response.status_code}"
    except Exception as e:
        error_message = f"Не удалось загрузить конфиги: {str(e)}"

    return templates.TemplateResponse(
        "index.html",
        {"request": request, "configs": configs, "error_message": error_message}
    )


if __name__ == "__main__":
    import uvicorn

    # Railway автоматически передает порт в переменную окружения PORT
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)