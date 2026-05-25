import random
import time
from datetime import datetime

# Configurations
NUM_LINES = 1000  # How many lines of logs to generate
OUTPUT_FILE = "sample_server.log"

# Sample data pools to mix and match
IPS = ["192.168.1.42", "10.0.0.7", "172.16.0.5", "192.168.1.100", "8.8.8.8"]
METHODS = ["GET", "POST", "PUT", "DELETE"]
ENDPOINTS = ["/api/users", "/api/login", "/api/users/12", "/index.html", "/api/checkout", "/assets/logo.png"]
STATUS_CODES = ["200", "201", "400", "401", "404", "500"]

def generate_perfect_line():
    """Generates a perfectly standard log line."""
    timestamp = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
    ip = random.choice(IPS)
    method = random.choice(METHODS)
    endpoint = random.choice(ENDPOINTS)
    status = random.choice(STATUS_CODES)
    resp_time = f"{random.randint(10, 500)}ms"
    return f"{timestamp} {ip} {method} {endpoint} {status} {resp_time}\n"

def generate_malformed_line():
    """Generates one of the specified anomalies (5-10% of total logs)."""
    anomaly_type = random.randint(1, 6)
    
    # 1. Different timestamp formats
    if anomaly_type == 1:
        formats = ["%Y/%m/%d %H:%M:%S", "%d-%b-%Y %H:%M:%S"]
        ts = datetime.utcnow().strftime(random.choice(formats))
        return f"{ts} 192.168.1.42 GET /api/users 200 142ms\n"
    
    # 2. Unix epoch timestamp
    elif anomaly_type == 2:
        return f"{int(time.time())} 10.0.0.7 POST /api/login 401 89ms\n"
    
    # 3. Response times in different units (seconds or raw numbers)
    elif anomaly_type == 3:
        ts = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
        unit = random.choice(["0.142s", "142"])
        return f"{ts} 192.168.1.42 GET /api/users 200 {unit}\n"
    
    # 4. Missing status code or replaced with '-'
    elif anomaly_type == 4:
        ts = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
        marker = random.choice(["-", ""])
        return f"{ts} 172.16.0.5 GET /api/users {marker} 53ms\n".replace("  ", " ")
    
    # 5. Completely broken line (blank lines or stack trace snippets)
    elif anomaly_type == 5:
        return random.choice([
            "\n",
            "  NullPointerException: auth token missing\n",
            "at com.server.auth.Filter.doFilter(Filter.java:42)\n"
        ])
    
    # 6. JSON-formatted line bolted on midway
    else:
        return '{"timestamp": "2026-05-25T11:00:00Z", "ip": "8.8.8.8", "method": "GET", "path": "/api/metrics", "status": 200, "duration_ms": 15}\n'

def main():
    print(f"Generating {NUM_LINES} log lines into '{OUTPUT_FILE}'...")
    
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        for _ in range(NUM_LINES):
            # Maintain a strict 7% anomaly rate to satisfy the "5-10%" rule
            if random.random() < 0.07:
                f.write(generate_malformed_line())
            else:
                f.write(generate_perfect_line())
                
    print("Success! File generated.")

if __name__ == "__main__":
    main()