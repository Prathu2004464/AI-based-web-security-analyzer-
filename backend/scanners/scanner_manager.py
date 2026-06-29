import asyncio
import logging
from concurrent.futures import ThreadPoolExecutor
from fastapi import WebSocket
from scanners.nmap_runner import run_nmap
from scanners.nikto_runner import run_nikto
from scanners.sqlmap_runner import run_sqlmap
from scanners.zap_runner import run_zap
from ai.analyzer import analyze
from utils.report_generator import generate_summary
from db.database import db
from schemas.scan_schema import create_report_doc

logger = logging.getLogger(__name__)


class WSManager:
    """Manages WebSocket connections for real-time scan progress updates."""
    
    def __init__(self):
        self.active_connections: dict[str, WebSocket] = {}

    async def connect(self, scan_id: str, ws: WebSocket):
        await ws.accept()
        self.active_connections[scan_id] = ws

    async def emit(self, scan_id: str, data: dict):
        ws = self.active_connections.get(scan_id)
        if ws:
            try:
                await ws.send_json(data)
            except Exception as e:
                logger.warning(f"[WS] Send error for {scan_id}: {e}")

    def disconnect(self, scan_id: str):
        self.active_connections.pop(scan_id, None)


ws_manager = WSManager()


async def run_all(target: str, scan_id: str):
    """
    Run all 4 security tools in PARALLEL using ThreadPoolExecutor.
    Each tool runs in its own thread. As each completes, a WebSocket
    progress event is emitted with the tool name and cumulative progress.
    """
    try:
        await db.scans.update_one({"scan_id": scan_id}, {"$set": {"status": "running"}})

        tools = [
            ("nmap", run_nmap, 25),
            ("nikto", run_nikto, 50),
            ("sqlmap", run_sqlmap, 75),
            ("zap", run_zap, 100),
        ]

        combined_results = {}
        loop = asyncio.get_event_loop()

        for name, _, _ in tools:
            await ws_manager.emit(scan_id, {"tool": name, "status": "running", "progress": 0})

        executor = ThreadPoolExecutor(max_workers=4)
        futures = {}
        for name, fn, progress_pct in tools:
            future = loop.run_in_executor(executor, fn, target)
            futures[name] = (future, progress_pct)

        for name, (future, progress_pct) in futures.items():
            try:
                result = await future
                combined_results[name] = result
                
                has_error = "error" in result and result["error"]
                status = "error" if has_error else "done"
                
                logger.info(f"[{scan_id}] {name} -> {status}" + (f" ({result.get('error', '')})" if has_error else ""))
                await ws_manager.emit(scan_id, {
                    "tool": name,
                    "status": status,
                    "progress": progress_pct
                })
            except Exception as e:
                logger.error(f"[{scan_id}] {name} EXCEPTION: {e}")
                combined_results[name] = {"error": str(e)}
                await ws_manager.emit(scan_id, {
                    "tool": name,
                    "status": "error",
                    "progress": progress_pct,
                    "error": str(e)
                })

        executor.shutdown(wait=False)

        # ---- AI Analysis Phase ----
        logger.info(f"[{scan_id}] Starting AI analysis...")
        await ws_manager.emit(scan_id, {"tool": "analysis", "status": "running", "progress": 100})

        vulns = await asyncio.to_thread(analyze, combined_results)

        summary = generate_summary(vulns)
        report_doc = create_report_doc(scan_id, target, vulns, summary)
        await db.reports.insert_one(report_doc)

        await db.scans.update_one({"scan_id": scan_id}, {"$set": {"status": "complete"}})

        logger.info(f"[{scan_id}] Scan complete — {len(vulns)} vulnerabilities found")
        await ws_manager.emit(scan_id, {"tool": "all", "status": "complete"})

    except Exception as e:
        logger.error(f"[{scan_id}] run_all FATAL: {e}", exc_info=True)
        await db.scans.update_one({"scan_id": scan_id}, {"$set": {"status": "failed"}})
        await ws_manager.emit(scan_id, {"tool": "all", "status": "failed", "error": str(e)})
