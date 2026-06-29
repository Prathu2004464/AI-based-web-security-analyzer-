import os
import time
import logging
import httpx
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

ZAP_PORT = int(os.getenv("ZAP_PORT", "8090"))
ZAP_URL = f"http://localhost:{ZAP_PORT}"
ZAP_API_KEY = os.getenv("ZAP_API_KEY", "")

def _zap_request(path: str, params: dict = None) -> dict:
    """Make a request to the ZAP REST API."""
    if params is None:
        params = {}
    params["apikey"] = ZAP_API_KEY
    url = f"{ZAP_URL}{path}"
    try:
        r = httpx.get(url, params=params, timeout=30.0)
        return r.json()
    except Exception as e:
        logger.error(f"[ZAP] API request failed: {path} -> {e}")
        return {}

def check_zap_running() -> bool:
    """Check if ZAP daemon is listening on the configured port."""
    try:
        r = httpx.get(f"{ZAP_URL}/JSON/core/view/version/", 
                       params={"apikey": ZAP_API_KEY}, timeout=3.0)
        return r.status_code == 200
    except Exception:
        return False

def _wait_for_scan(scan_type: str, scan_id: str, max_wait: int = 120) -> bool:
    """Poll ZAP until the given scan (spider or ascan) reaches 100% or times out."""
    if scan_type == "spider":
        status_path = "/JSON/spider/view/status/"
    else:
        status_path = "/JSON/ascan/view/status/"

    start = time.time()
    while time.time() - start < max_wait:
        resp = _zap_request(status_path, {"scanId": scan_id})
        status = resp.get("status", "0")
        try:
            pct = int(status)
        except (ValueError, TypeError):
            pct = 0

        if pct >= 100:
            return True
        logger.debug(f"[ZAP] {scan_type} progress: {pct}%")
        time.sleep(3)

    logger.warning(f"[ZAP] {scan_type} timed out after {max_wait}s")
    return False

def run_zap(target: str) -> dict:
    """
    Run OWASP ZAP spider + active scan against the target.
    ZAP must be running in daemon mode:
      zap.bat -daemon -port 8090 -config api.key=<your_key>
    """
    logger.info(f"[ZAP] Starting scan on {target}")

    if not check_zap_running():
        logger.warning(f"[ZAP] ZAP is NOT running on {ZAP_URL}")
        return {
            "error": f"ZAP daemon is not running on port {ZAP_PORT}. "
                     f"Start it with: zap.bat -daemon -port {ZAP_PORT} -config api.key={ZAP_API_KEY}",
            "alerts": []
        }

    try:
        # Step 1: Spider the target
        logger.info(f"[ZAP] Starting spider on {target}")
        spider_resp = _zap_request("/JSON/spider/action/scan/", {"url": target, "maxChildren": "10"})
        spider_id = spider_resp.get("scan", "0")
        
        _wait_for_scan("spider", spider_id, max_wait=60)
        logger.info("[ZAP] Spider complete")

        # Step 2: Active Scan
        logger.info(f"[ZAP] Starting active scan on {target}")
        ascan_resp = _zap_request("/JSON/ascan/action/scan/", {"url": target, "recurse": "true"})
        ascan_id = ascan_resp.get("scan", "0")
        
        _wait_for_scan("ascan", ascan_id, max_wait=120)
        logger.info("[ZAP] Active scan complete")

        # Step 3: Get Alerts
        alerts_resp = _zap_request("/JSON/core/view/alerts/", {"baseurl": target, "start": "0", "count": "50"})
        raw_alerts = alerts_resp.get("alerts", [])

        formatted_alerts = []
        seen = set()
        for a in raw_alerts:
            key = f"{a.get('alert','')}-{a.get('risk','')}"
            if key in seen:
                continue
            seen.add(key)

            formatted_alerts.append({
                "alert": a.get("alert", "Unknown"),
                "risk": a.get("risk", "Informational"),
                "confidence": a.get("confidence", ""),
                "description": a.get("description", ""),
                "solution": a.get("solution", ""),
                "url": a.get("url", target),
                "cweId": a.get("cweid", ""),
                "wascId": a.get("wascid", "")
            })

        logger.info(f"[ZAP] Found {len(formatted_alerts)} unique alerts")
        return {
            "alerts": formatted_alerts,
            "total_alerts": len(formatted_alerts)
        }

    except Exception as e:
        logger.error(f"[ZAP] Error: {e}")
        return {"error": str(e), "alerts": []}
