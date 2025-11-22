# dagaachu_plugin/dagaachu_plugin.py
from pathlib import Path

from airflow.plugins_manager import AirflowPlugin
from fastapi import FastAPI
from fastapi.responses import FileResponse

PLUGIN_DIR = Path(__file__).parent

app = FastAPI(title="Daggie React App", version="1.0.0")


@app.get("/daggie.js")
async def serve_react_component():
    js_file_path = PLUGIN_DIR / "daggie.js"
    return FileResponse(
        path=str(js_file_path),
        media_type="application/javascript",
        filename="daggie.js",
    )


class DaggieReactAppPlugin(AirflowPlugin):
    name = "daggie_react_app"

    fastapi_apps = [
        {
            "app": app,
            "url_prefix": "/daggie-react-app",
            "name": "Daggie React App",
        }
    ]

    react_apps = [
        {
            "name": "🔍 Daggie Quality Checkup",
            "bundle_url": "/daggie-react-app/daggie.js",
            "destination": "dag",
            "url_route": "daggie-react-app",
        }
    ]