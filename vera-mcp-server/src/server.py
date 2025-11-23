from dotenv import load_dotenv
import os
from pathlib import Path

# Load .env from parent directory (AETERNUS root)
env_path = Path(__file__).parent.parent.parent / '.env'
load_dotenv(dotenv_path=env_path)

from mcp.server.fastmcp import FastMCP
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from .core.pipeline import VeraPipeline
from .db import database
from .config import Config

# Initialize FastMCP Server (for MCP clients)
mcp = FastMCP("vera-engine")

# Initialize FastAPI App (for Frontend HTTP)
app = FastAPI()

# Enable CORS for all origins (development only - restrict in production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount Static Files (to serve videos)
# Ensure workspace dir exists
os.makedirs(Config.WORKSPACE_DIR, exist_ok=True)
app.mount("/api/files", StaticFiles(directory=Config.WORKSPACE_DIR), name="files")

# Initialize Pipeline
pipeline = VeraPipeline()

# Initialize Database
database.init_db()

# --- Core Pipeline Tools ---

@mcp.tool()
async def generate_asset(prompt: str, image_url: str = None) -> str:
    """Generate a photorealistic asset using FLUX 1.1 Pro."""
    return pipeline.flux.generate_asset(prompt, context=None, image_url=image_url)

@mcp.tool()
async def inpaint_video(video_path: str, mask_data: dict) -> dict:
    """Remove object from video using ProPainter."""
    return pipeline.propainter.inpaint_video(video_path, mask_data)

@mcp.tool()
async def run_full_pipeline(video_path: str, prompt: str, click_x: int, click_y: int, mask_data: dict = None, project_id: int = 1, image_url: str = None) -> dict:
    """Run the simplified pipeline: ProPainter + FLUX."""
    result = pipeline.run_full_pipeline(video_path, prompt, [click_x, click_y], mask_data, image_url)
    if result["status"] == "success":
        # Save the generated image asset
        database.add_asset(project_id, "image", result["asset_url"], {"prompt": prompt})

        # Save the composited video asset if available
        if "video_url" in result:
             database.add_asset(project_id, "video", result["video_url"], {"prompt": prompt, "source": video_path})

    return result

# --- Database Tools ---

@mcp.tool()
async def create_project(name: str) -> int:
    return database.create_project(name)

@mcp.tool()
async def get_project_assets(project_id: int) -> list:
    return database.get_assets(project_id)

@mcp.tool()
async def save_chat_message(project_id: int, role: str, content: str) -> int:
    return database.add_message(project_id, role, content)

@mcp.tool()
async def get_chat_history(project_id: int) -> list:
    return database.get_chat_history(project_id)

# --- REST API Endpoints for Frontend ---

@app.post("/tools/save_chat_message")
async def api_save_chat_message(data: dict):
    return database.add_message(data["project_id"], data["role"], data["content"])

@app.post("/tools/get_chat_history")
async def api_get_chat_history(data: dict):
    return database.get_chat_history(data["project_id"])

@app.post("/tools/run_full_pipeline")
async def api_run_full_pipeline(data: dict):
    # Wrapper to call the pipeline tool logic
    return await run_full_pipeline(
        data["video_path"],
        data["prompt"],
        data["click_x"],
        data["click_y"],
        data.get("mask_data"),
        data.get("project_id", 1),
        data.get("image_url")
    )

@app.post("/tools/generate_asset")
async def api_generate_asset(data: dict):
    # Direct FLUX generation endpoint
    return await generate_asset(data["prompt"], data.get("image_url"))

@app.post("/tools/inpaint_video")
async def api_inpaint_video(data: dict):
    # Direct ProPainter inpainting endpoint
    return await inpaint_video(data["video_path"], data["mask_data"])

if __name__ == "__main__":
    # Run FastAPI on port 8000
    uvicorn.run(app, host="0.0.0.0", port=8000)
