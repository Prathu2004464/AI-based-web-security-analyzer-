# Database Collections

Database: `securescan`

## 1. `scans`
Stores the high-level information about a scan request.
- `scan_id` (string, unique): UUID for the scan
- `target` (string): Target URL or IP
- `status` (string): Enum ("pending", "running", "complete", "failed")
- `timestamp` (datetime): When the scan was initiated

## 2. `vulnerabilities`
*(Embedded within reports, but documented here for clarity)*
- `title` (string)
- `severity` (string): Enum ("Critical", "High", "Medium", "Low", "Info")
- `description` (string)
- `recommendation` (string)
- `source` (string): Scanner name (e.g., nmap, nikto, zap)

## 3. `reports`
Stores the complete analysis of a scan after all scanners finish.
- `scan_id` (string, unique): Maps to `scans.scan_id`
- `target` (string)
- `timestamp` (datetime): When the report was generated
- `vulnerabilities` (list of Vulnerability objects)
- `summary` (dict): Counts for each severity `{"Critical": 0, "High": 1, ...}`

## 4. `chat_logs`
Stores conversations between the user and the AI assistant regarding a specific scan.
- `scan_id` (string, index): The scan context
- `question` (string): The user's prompt
- `answer` (string): The AI's response
- `timestamp` (datetime)
