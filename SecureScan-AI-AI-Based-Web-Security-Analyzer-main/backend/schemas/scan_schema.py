# Schemas define the document structure for MongoDB
from datetime import datetime

def create_scan_doc(scan_id: str, target: str, status: str = "pending") -> dict:
    return {
        "scan_id": scan_id,
        "target": target,
        "status": status,
        "timestamp": datetime.utcnow()
    }

def create_report_doc(scan_id: str, target: str, vulnerabilities: list, summary: dict) -> dict:
    return {
        "scan_id": scan_id,
        "target": target,
        "timestamp": datetime.utcnow(),
        "vulnerabilities": vulnerabilities,
        "summary": summary
    }

def create_chat_log_doc(scan_id: str, question: str, answer: str) -> dict:
    return {
        "scan_id": scan_id,
        "question": question,
        "answer": answer,
        "timestamp": datetime.utcnow()
    }
