from __future__ import annotations
# from datetime import datetime, timezone
from datetime import datetime, timezone as dt_timezone
from typing import Any
from zoneinfo import ZoneInfo
from praxis.tools.base import Tool, ToolResult

class DateTimeTool(Tool):
    name ="get_current_datetime"
    description = (
        "Get the current date and time. Returns ISO format by default, "
        "or a custom strftime format if specified. Useful for reports and timestamps."
    )
    def parameters_schema(self) -> dict[str, Any]:
        return{
            "type":"object",
            "properties":{
                "format":{
                    "type": "string",
                    "description": (
                        "Optional strftime format. Examples: "
                        "'%Y-%m-%d' for '2025-12-07', "
                        "'%d/%m/%Y %H:%M' for '07/12/2025 14:30'. "
                        "If omitted, returns ISO format."
                    ),

                },
                "timezone": {
                    "type":"string",
                    "description": (
                        "Optional timezone name (e.g., 'Asia/Riyadh', 'UTC'). "
                        "Defaults to UTC."
                    )
                },
              
            },
            "required": [],
            "additionalProperties": False,
        }
    def execute(self,*,format:str | None = None,timezone:str | None = None)-> ToolResult:
        try:
            tz = ZoneInfo(timezone) if timezone else dt_timezone.utc
            now =datetime.now(tz)
            formatted = now.strftime(format) if format else now.isoformat()
            return ToolResult(
                success=True,
                output=formatted,
                raw_data={
                    "iso": now.isoformat(),
                    "timezone": str(now.tzinfo),
                    "format_used": format or "iso",
                }
            )
        except Exception as e:
            return ToolResult(
                success=False,
                output="",
                error=f"{type(e).__name__}: {e}",
            )
