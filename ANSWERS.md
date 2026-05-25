Question 1: How to run
Answer:

Markdown
### 1. How to Run
This project requires Python 3.x and relies strictly on built-in standard libraries (`sys`, `os`, `re`, `json`, `datetime`, `random`). No external package installations (`pip`) are required.

- **To generate test log data:**
  ```bash
  python generate_logs.py
To analyze a log file:

Bash
python analyzer.py <path_to_log_file>
Example:

Bash
python analyzer.py sample_server.log

### Question 2: Stack choice
**Answer:**
```markdown
### 2. Stack Choice
I chose **Python** because text file tokenization and data pipeline sanitization are natively straightforward using its core toolkit. It handles varying data string structures seamlessly, and leveraging standard tools like `json.loads()` enables handling mixed multi-format log streaming (like JSON bolted inside plain text strings) without bloated third-party dependencies.

*What would have been a worse choice?*
Low-level languages like C or completely unstructured shell scripts would be less optimal. Shell scripts (e.g., raw complex `awk`/`sed` piping) become fragile and difficult to maintain when evaluating nested multi-line exception trace blocks or validating embedded JSON entries dynamically.
Question 3: One real edge case
Answer:

Markdown
### 3. One Real Edge Case
* File: `analyzer.py`
* Implementation: lines 11–19 inside `parse_log_line()`

**Edge Case Handled:** Inverted format structures, specifically text files containing mixed row variants where someone bolted JSON-formatted strings mid-stream into standard plain text logs. 

**What happens without this handling:** A naive string split delimiter parsing strategy would misread the raw bracket tokens `{` as components like the client IP or HTTP verbs, throwing unhandled conversion exceptions (`ValueError`) or parsing nonsense data downstream, crashing the script pipeline on large files.
Question 4: AI usage
Answer:

Markdown
### 4. AI Usage
I used Gemini to help break down the assessment requirements, generate a standalone mock logs constructor code snippet mimicking production anomalies (5–10% error density variants), and assist in structuring the pipeline parser methods inside `analyzer.py`. 

*What I changed:* The initial layout suggested utilizing regex matching for every single parameter token. I adjusted this to combine native structural index checks (`.startswith()`) and token splitting fallback strategies. This ensures better real-world performance overhead over large text inputs rather than executing redundant heavy regex evaluations across thousands of clean rows.
Question 5: Honest gap
Answer:

Markdown
### 5. Honest Gap
Currently, the analyzer operates completely in-memory line-by-line during string scanning execution. While it protects memory footprint streams well, the computation metrics (like average processing latencies) are calculated continuously via an active appended array list (`response_times`). On massive multi-gigabyte production logs containing hundreds of millions of lines, this array will cause high RAM inflation over time.

*How to fix it with another day:*
I would refactor the collection storage metrics into a rolling aggregation state algorithm (tracking just `total_duration` and `valid_duration_count` metrics concurrently) to achieve a constant $O(1)$ memory consumption baseline irrespective of how many gigabytes the target tracking log file scales to.