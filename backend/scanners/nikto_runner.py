import subprocess
import re
import logging
import shutil

logger = logging.getLogger(__name__)

def run_nikto(target: str) -> dict:
    """
    Run Nikto on Windows via Perl or WSL.
    
    Nikto requires Perl. On Windows, there are two approaches:
      1. Strawberry Perl installed + nikto.pl from GitHub
      2. WSL with nikto installed (wsl nikto -h ...)
    
    This runner tries both: first native 'nikto' on PATH, then WSL fallback.
    Output is parsed from stdout text (Nikto's JSON output is unreliable on Windows).
    """
    logger.info(f"[NIKTO] Starting scan on {target}")

    nikto_cmd = shutil.which("nikto") or shutil.which("nikto.pl")
    use_wsl = False

    if not nikto_cmd:
        # Try WSL
        wsl_path = shutil.which("wsl")
        if wsl_path:
            nikto_cmd = "wsl"
            use_wsl = True
            logger.info("[NIKTO] Using WSL to run nikto")
        else:
            return {"error": "nikto is not installed. Install Perl + Nikto or use WSL. See: https://github.com/sullo/nikto"}

    try:
        if use_wsl:
            cmd = ["wsl", "nikto", "-h", target, "-maxtime", "120s", "-nointeractive"]
        else:
            cmd = [nikto_cmd, "-h", target, "-maxtime", "120s", "-nointeractive"]

        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=180,
            check=False
        )

        output = result.stdout + "\n" + result.stderr
        
        if not output.strip():
            return {"error": "nikto produced no output"}

        # Parse Nikto text output line by line
        findings = []
        server_info = ""
        
        for line in output.split("\n"):
            line = line.strip()
            
            if "+ Server:" in line:
                server_info = line.replace("+ Server:", "").strip()
            
            if line.startswith("+ ") and not line.startswith("+ Target") and not line.startswith("+ Start") and not line.startswith("+ End"):
                if any(skip in line for skip in ["host(s) tested", "item(s) reported", "error(s)"]):
                    continue
                    
                osvdb_match = re.search(r'OSVDB-(\d+)', line)
                osvdb_id = osvdb_match.group(1) if osvdb_match else ""
                
                msg = line[2:].strip()
                
                if len(msg) > 10:
                    findings.append({
                        "id": f"NIKTO-{len(findings)+1}",
                        "osvdbid": osvdb_id,
                        "msg": msg,
                        "url": target
                    })

        logger.info(f"[NIKTO] Found {len(findings)} findings")
        return {
            "findings": findings,
            "server": server_info,
            "total_findings": len(findings)
        }

    except subprocess.TimeoutExpired:
        logger.warning("[NIKTO] Scan timed out after 3 minutes")
        return {"error": "nikto scan timed out (3 min limit)"}
    except FileNotFoundError:
        return {"error": "nikto is not installed. Install Perl + Nikto or use WSL."}
    except Exception as e:
        logger.error(f"[NIKTO] Unexpected error: {e}")
        return {"error": str(e)}
