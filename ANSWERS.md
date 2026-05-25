# Dev Weekends Fellowship 2026 — Technical Assessment Answers

This repository contains a lightweight, zero-dependency server log generation and parsing pipeline designed to cleanly intercept malformed structures, tracking runtime anomalies without breaking production workflows.

---

## 1. How to Run

This project requires Python 3.x and relies strictly on built-in standard libraries (`sys`, `os`, `re`, `json`, `datetime`, `random`). No external package installations are required.

* **To generate test log data (creates a file with 5–10% malformed data):**
  ```bash
  python generate_logs.py


* ** To run the live dashboard analyzer:
  ```bash
  python analyzer.py sample_server.log

## 2. Stack Choice
I chose Python because text file tokenization and string sanitization are natively straightforward using its core toolkit. It handles varying data string structures seamlessly, and leveraging standard tools like json.loads() enables handling mixed multi-format log streaming (like JSON bolted inside plain text strings) without bloated third-party dependencies.

What would have been a worse choice?
Low-level languages like C or completely unstructured shell scripts would be less optimal here. Shell scripts (e.g., raw complex awk/sed piping) become fragile and difficult to maintain when evaluating nested multi-line exception trace blocks or validating embedded JSON entries dynamically.

## 3. One Real Edge Case Handled
File: analyzer.py

Implementation: Lines 11–19 inside parse_log_line()

Edge Case
Inverted format structures, specifically text files containing mixed row variants where someone bolted JSON-formatted strings mid-stream into standard plain text logs.

Why it matters
A naive string-split delimiter parsing strategy would misread the raw bracket tokens { as components like the client IP or HTTP verbs, throwing unhandled conversion exceptions (ValueError) or parsing nonsense data downstream, crashing the script pipeline on large files. The parser explicitly catches these structures first and decodes them via structural isolation.

## 4. AI Usage Statement
I utilized an AI assistant to accelerate the structural scaffolding of the project, specifically to rapidly brainstorm variant types for the mock logs constructor (ensuring a precise 5–10% error density distribution) and to structure the initial regex boundary concepts for the analyzer dashboard.

Human-in-the-loop adjustments
The initial layout generated suggested utilizing regex matching patterns for every single row parameter token. I actively refactored this approach to combine simple, lightning-fast native index lookups (.startswith()) and token split fallback methods. This significantly optimized performance overhead, ensuring the analyzer doesn't drop computation speeds when processing tens of thousands of clean lines.

## 5. Honest Gap & Production Limitations
Currently, the analyzer operates completely in-memory during string scanning execution. While it protects memory footprint streams well by reading line-by-line, the metrics computation (like calculating average processing latencies) relies on an active appended list array (response_times).

On massive multi-gigabyte production logs containing hundreds of millions of lines, this array will cause high RAM inflation over time.

Future ImprovementsGiven another day, I would refactor the collection metrics to use a running aggregation state algorithm—tracking only a running total and a valid counter simultaneously ($O(1)$ memory consumption baseline). This ensures memory efficiency remains constant irrespective of file scale.
