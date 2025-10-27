"""
Simple web interface for making calls with diffrent languagess
"""

import asyncio
import logging
from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
import uvicorn
from make_call import make_call
import os
from datetime import datetime

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("web-interface")

# Create FastAPI app
app = FastAPI(title="Voice Call Interface", version="1.0.0")

# Set up templates
templates = Jinja2Templates(directory="templates")

# Create templates directory if it doesn't exist
os.makedirs("templates", exist_ok=True)
os.makedirs("static", exist_ok=True)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Store call history
call_history = []


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Main page with call form"""
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "call_history": call_history[-10:],  # Show last 10 calls
        },
    )


@app.post("/make-call")
async def make_call_endpoint(
    request: Request, language: str = Form(...), phone_number: str = Form(None)
):
    """Endpoint to make a call with the given language"""
    try:
        if not language.strip():
            raise HTTPException(status_code=400, detail="Language is required")

        # Use default phone number if not provided
        if not phone_number or not phone_number.strip():
            phone_number = "+17783589263"  # Default phone number

        logger.info(f"Initiating call for language: {language}, phone: {phone_number}")

        # Add to call history
        call_entry = {
            "language": language,
            "phone_number": phone_number,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "status": "Initiating...",
        }
        call_history.append(call_entry)

        # Start the call asynchronously
        asyncio.create_task(process_call(language, phone_number, len(call_history) - 1))

        return JSONResponse(
            {
                "success": True,
                "message": f"Call initiated in {language} language to {phone_number}",
                "language": language,
                "phone_number": phone_number,
            }
        )

    except Exception as e:
        logger.error(f"Error initiating call: {e}")
        return JSONResponse(
            {"success": False, "message": f"Failed to initiate call: {str(e)}"},
            status_code=500,
        )


async def process_call(language: str, phone_number: str, history_index: int):
    """Process the call in background"""
    try:
        call_history[history_index]["status"] = "Setting up..."
        logger.info(f"Processing call for language {language} to {phone_number}")

        # Make the actual call
        call_info = await make_call(language, phone_number)

        # Update with call info
        call_history[history_index]["room_name"] = call_info.get("room_name")
        call_history[history_index]["call_id"] = call_info.get("call_id")

        if call_info["status"] == "call_initiated":
            call_history[history_index]["status"] = "Call Connected"
            logger.info(f"Call connected for language {language}")

            # Here you would normally wait for call completion or monitor the room
            # For now, we'll just keep it as "Call Connected" until manually terminated

        elif call_info["status"] == "failed":
            call_history[history_index]["status"] = (
                f"Failed: {call_info.get('error', 'Unknown error')}"
            )
            logger.error(f"Call failed for language {language}")

    except Exception as e:
        call_history[history_index]["status"] = f"Failed: {str(e)}"
        logger.error(f"Call failed for language {language}: {e}")


@app.get("/status/{call_id}")
async def get_call_status(call_id: str):
    """Get the status of a call for a specific call ID"""
    try:
        call_index = int(call_id)
        if 0 <= call_index < len(call_history):
            return JSONResponse(call_history[call_index])
    except (ValueError, IndexError):
        pass

    return JSONResponse({"error": "Call not found"}, status_code=404)


@app.get("/history")
async def get_call_history():
    """Get the call history"""
    return JSONResponse({"calls": call_history[-20:]})  # Last 20 calls


@app.post("/terminate-call/{call_index}")
async def terminate_call(call_index: int):
    """Manually terminate a call and mark it as completed"""
    try:
        if 0 <= call_index < len(call_history):
            call_entry = call_history[call_index]
            if "Call Connected" in call_entry["status"]:
                call_entry["status"] = "Completed"
                call_entry["terminated_at"] = datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                )
                logger.info(
                    f"Call terminated manually for {call_entry.get('language', 'unknown')}"
                )
                return JSONResponse(
                    {"success": True, "message": "Call terminated successfully"}
                )
            else:
                return JSONResponse(
                    {"success": False, "message": "Call is not active"}, status_code=400
                )
        else:
            return JSONResponse(
                {"success": False, "message": "Call not found"}, status_code=404
            )
    except Exception as e:
        logger.error(f"Error terminating call: {e}")
        return JSONResponse({"success": False, "message": str(e)}, status_code=500)


if __name__ == "__main__":
    uvicorn.run("web_interface:app", host="127.0.0.1", port=8080, reload=True)
