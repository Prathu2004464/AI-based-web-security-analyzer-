import subprocess
import os
import sys
import re
import logging
import shutil
import tempfile

logger = logging.getLogger(__name__)

def run_sqlmap(target: str) -> dict:
    """
    Run SQLMap on Windows.
    SQLMap is Python-based, so it runs directly with: python sqlmap.py -u <target> --batch
    
    Tries in order:
      1. 'sqlmap' on PATH (pip install sqlmap)
      2. 'python -m sqlmap' 
      3. Direct path to sqlmap.py if SQLMAP_PATH env var is set
    """
    logger.info(f"[SQLMAP] Starting scan on {target}")

    # SQLMap needs a URL with a parameter to test injection on
    test_url = target
    if "?" not in test_url:
        test_url = f"{target}/listproducts.php?cat=1"
        logger.info(f"[SQLMAP] No query params in target, using test URL: {test_url}")

    tmp_dir = os.path.join(tempfile.gettempdir(), f"sqlmap_output_{os.getpid()}")

    # Find sqlmap
    sqlmap_cmd = shutil.which("sqlmap")
    cmd = None

    if sqlmap_cmd:
        cmd = [sqlmap_cmd]
    else:
        cmd = [sys.executable, "-m", "sqlmap"]

    try:
        full_cmd = cmd + [
            "-u", test_url,
            "--batch",
            "--level=1",
            "--risk=1",
            "--threads=4",
            f"--output-dir={tmp_dir}",
            "--flush-session",
            "--timeout=30",
        ]

        logger.info(f"[SQLMAP] Running: {' '.join(full_cmd)}")

        result = subprocess.run(
            full_cmd,
            capture_output=True,
            text=True,
            timeout=300,
            check=False
        )

        output = result.stdout + "\n" + result.stderr

        # Parse sqlmap output for injection findings
        injections = []
        current_param = ""
        current_type = ""

        for line in output.split("\n"):
            stripped = line.strip()

            param_match = re.search(r"Parameter:\s+(.+)", stripped)
            if param_match:
                current_param = param_match.group(1).strip()

            type_match = re.search(r"Type:\s+(.+)", stripped)
            if type_match:
                current_type = type_match.group(1).strip()

            payload_match = re.search(r"Payload:\s+(.+)", stripped)
            if payload_match:
                payload = payload_match.group(1).strip()
                injections.append({
                    "parameter": current_param,
                    "type": current_type,
                    "payload": payload
                })

            vuln_match = re.search(r"(?:GET|POST)\s+parameter\s+'([^']+)'\s+is\s+vulnerable", stripped)
            if vuln_match and not any(i["parameter"].endswith(vuln_match.group(1)) for i in injections):
                injections.append({
                    "parameter": vuln_match.group(1),
                    "type": "SQL Injection (detected)",
                    "payload": "See sqlmap output for details"
                })

        not_injectable = "all tested parameters do not appear to be injectable" in output.lower()
        
        logger.info(f"[SQLMAP] Found {len(injections)} injection points")
        return {
            "injections": injections,
            "total_found": len(injections),
            "target_tested": test_url,
            "injectable": len(injections) > 0 and not not_injectable
        }

    except subprocess.TimeoutExpired:
        logger.warning("[SQLMAP] Scan timed out after 5 minutes")
        return {"error": "sqlmap scan timed out (5 min limit)"}
    except FileNotFoundError:
        return {"error": "sqlmap is not installed. Run: pip install sqlmap"}
    except Exception as e:
        logger.error(f"[SQLMAP] Unexpected error: {e}")
        return {"error": str(e)}
    finally:
        try:
            if os.path.exists(tmp_dir):
                shutil.rmtree(tmp_dir, ignore_errors=True)
        except Exception:
            pass
