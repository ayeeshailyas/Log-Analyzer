import sys
import os
import re
import json

def parse_log_line(line):
    """
    Attempts to parse a single log line.
    Returns a tuple: (status_code, response_time_ms, is_malformed, reason)
    """
    cleaned_line = line.strip()
    if not cleaned_line:
        return None, None, True, "Blank line"

    # 1. Handle JSON-bolted entries midway
    if cleaned_line.startswith('{') and cleaned_line.endswith('}'):
        try:
            data = json.loads(cleaned_line)
            status = str(data.get("status", ""))
            
            # Extract duration safely
            duration = data.get("duration_ms") or data.get("duration", 0)
            return status, float(duration), False, None
        except Exception:
            return None, None, True, "Invalid JSON format"

    # 2. Catch apparent stack traces or raw text errors
    if "Exception" in line or line.strip().startswith("at "):
        return None, None, True, "Stack trace / Runtime exception snippet"

    # 3. Handle standard line parsing via Regex
    # Matches a rough pattern: [Timestamp] [IP] [Method] [Path] [Status] [Duration]
    # We use a relaxed regex to capture the tokens even if values are weird
    tokens = cleaned_line.split()
    
    if len(tokens) < 4:
        return None, None, True, f"Incomplete log structure (only {len(tokens)} tokens found)"

    # Let's check status code (usually the second to last element if duration is last)
    # Standard line: 2026-05-25T11:00:00Z 192.168.1.42 GET /api/users 200 142ms
    status = "-"
    duration_str = ""
    
    if len(tokens) >= 6:
        status = tokens[-2]
        duration_str = tokens[-1]
    elif len(tokens) == 5:
        status = tokens[-1] # Missing duration entirely

    # Validate status code
    if status in ["-", ""] or not status.isdigit():
        return None, None, True, f"Missing or invalid status code ('{status}')"

    # Normalize response time to milliseconds
    ms_value = 0.0
    if duration_str:
        try:
            if duration_str.endswith("ms"):
                ms_value = float(duration_str.replace("ms", ""))
            elif duration_str.endswith("s"):
                ms_value = float(duration_str.replace("s", "")) * 1000
            else:
                ms_value = float(duration_str) # Pure numeric string fallback
        except ValueError:
            return status, None, True, f"Unparseable response time unit ('{duration_str}')"

    # Check for non-standard timestamp variants as an anomaly note, but keep processing if valid
    timestamp = tokens[0]
    if "/" in timestamp or "-" in timestamp and "T" not in timestamp:
        return status, ms_value, False, "Legacy timestamp format (Processed successfully)"

    return status, ms_value, False, None


def generate_dashboard(file_path):
    if not os.path.exists(file_path):
        print(f"❌ Error: File '{file_path}' does not exist.")
        return

    total_lines = 0
    successful_requests = 0  # 2xx codes
    client_errors = 0        # 4xx codes
    server_errors = 0        # 5xx codes
    malformed_count = 0
    
    # Track reasons for pipeline failures
    anomaly_counters = {}
    response_times = []

    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            total_lines += 1
            status, duration, is_malformed, reason = parse_log_line(line)
            
            if is_malformed:
                malformed_count += 1
                anomaly_counters[reason] = anomaly_counters.get(reason, 0) + 1
                # If we still recovered a status code despite an error, classify it
                if not status: 
                    continue 

            if status:
                if status.startswith("2"):
                    successful_requests += 1
                elif status.startswith("4"):
                    client_errors += 1
                elif status.startswith("5"):
                    server_errors += 1
            
            if duration is not None:
                response_times.append(duration)

    # Computations
    valid_lines = total_lines - malformed_count
    malformed_rate = (malformed_count / total_lines * 100) if total_lines > 0 else 0
    avg_latency = (sum(response_times) / len(response_times)) if response_times else 0

    # Output Terminal Dashboard
    print("\n" + "="*50)
    print(" 📊 SERVER LOG ANALYZER DASHBOARD")
    print("="*50)
    print(f"Target Log File:      {file_path}")
    print(f"Total Lines Scanned:  {total_lines:,}")
    print(f"Valid Lines Parsed:   {valid_lines:,}")
    print(f"Malformed Lines:      {malformed_count:,} ({malformed_rate:.2f}%)")
    print("-"*50)
    print("📈 TRAFFIC & PERFORMANCE METRICS")
    print(f"  • Successful (2xx):  {successful_requests:,}")
    print(f"  • Client Errors (4xx): {client_errors:,}")
    print(f"  • Server Errors (5xx): {server_errors:,}")
    print(f"  • Avg Latency:        {avg_latency:.2f} ms")
    print("-"*50)
    print("⚠️ MALFORMED DATA & ANOMALY BREAKDOWN")
    
    if anomaly_counters:
        for reason, count in anomaly_counters.items():
            print(f"  • [{count:3,} occurrences] -> {reason}")
    else:
        print("  • No anomalies detected! Perfectly clean file.")
    print("="*50 + "\n")


if __name__ == "__main__":
    # Accept file path from terminal argument or fall back to default
    if len(sys.argv) > 1:
        log_file = sys.argv[1]
    else:
        log_file = "sample_server.log"
        
    generate_dashboard(log_file)