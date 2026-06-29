import subprocess
import os
import logging
import xml.etree.ElementTree as ET
import shutil

logger = logging.getLogger(__name__)

def run_nmap(target: str) -> dict:
    """
    Run Nmap on Windows via subprocess.
    Nmap must be installed and on PATH (or at C:\\Program Files (x86)\\Nmap\\nmap.exe).
    Uses -sV for service/version detection, outputs XML to stdout.
    """
    logger.info(f"[NMAP] Starting scan on {target}")

    # Find nmap executable
    nmap_cmd = shutil.which("nmap")
    if not nmap_cmd:
        # Try default Windows install path
        default_path = r"C:\Program Files (x86)\Nmap\nmap.exe"
        if os.path.exists(default_path):
            nmap_cmd = default_path
        else:
            logger.warning("[NMAP] nmap not found on PATH or default install location")
            return {"error": "nmap is not installed. Install from https://nmap.org/download.html"}

    try:
        result = subprocess.run(
            [nmap_cmd, "-sV", "--top-ports", "100", "-T4", "-oX", "-", target],
            capture_output=True,
            text=True,
            timeout=300,
            check=False
        )

        if result.returncode != 0 and not result.stdout:
            logger.error(f"[NMAP] Failed with error: {result.stderr}")
            return {"error": f"nmap scan failed: {result.stderr[:200]}"}

        # Parse the XML output
        ports = []
        try:
            root = ET.fromstring(result.stdout)
            for host in root.findall("host"):
                addr_el = host.find("address")
                host_ip = addr_el.get("addr", "unknown") if addr_el is not None else "unknown"

                for ports_node in host.findall("ports"):
                    for port in ports_node.findall("port"):
                        port_id = port.get("portid")
                        protocol = port.get("protocol")

                        state_el = port.find("state")
                        state_val = state_el.get("state", "unknown") if state_el is not None else "unknown"

                        service_el = port.find("service")
                        service_name = service_el.get("name", "unknown") if service_el is not None else "unknown"
                        service_version = service_el.get("version", "") if service_el is not None else ""
                        service_product = service_el.get("product", "") if service_el is not None else ""

                        if state_val == "open":
                            version_str = f"{service_product} {service_version}".strip() or "unknown"
                            ports.append({
                                "port": int(port_id),
                                "protocol": protocol,
                                "state": state_val,
                                "service": service_name,
                                "version": version_str,
                                "host": host_ip
                            })

            logger.info(f"[NMAP] Found {len(ports)} open ports")
            return {"ports": ports, "total_open": len(ports)}

        except ET.ParseError as e:
            logger.error(f"[NMAP] XML parse error: {e}")
            return {"error": f"Failed to parse nmap XML output: {e}", "raw_output": result.stdout[:500]}

    except subprocess.TimeoutExpired:
        logger.warning("[NMAP] Scan timed out after 5 minutes")
        return {"error": "nmap scan timed out (5 min limit)"}
    except FileNotFoundError:
        logger.error("[NMAP] nmap executable not found")
        return {"error": "nmap is not installed. Install from https://nmap.org/download.html"}
    except Exception as e:
        logger.error(f"[NMAP] Unexpected error: {e}")
        return {"error": str(e)}
