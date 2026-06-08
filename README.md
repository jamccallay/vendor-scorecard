Create a new file named README.md and paste this entire block:
markdown# Vendor Performance Scorecard Generator

A command-line tool that evaluates BPO and vendor partner performance across
eight operational metrics, scores each against P90 benchmarks, calculates a
weighted composite score, and generates a formatted report with an AI-written
operational assessment. Built by a Senior Operations Manager who managed
offshore vendor teams in the Philippines and Mexico and previously built these
reviews manually.

---

## The Problem

Monthly vendor business reviews require compiling performance data across
multiple metrics, scoring each against internal benchmarks, identifying
strengths and risks, and writing a narrative assessment for senior leadership.
Done manually, this process takes hours — pulling data from multiple sources,
normalizing it, calculating scores, and drafting language that is direct enough
for leadership but defensible enough to share with the vendor.

This tool formalizes that process into a repeatable, documented workflow that
produces a consistent scorecard in minutes.

---

## What It Does

- Accepts 60-day rolling performance data for a single vendor
- Scores eight metrics against hardcoded P90 benchmarks
- Applies weighted scoring to calculate a composite performance score
- Classifies the vendor as Preferred, Standard, or Blacklist
- Surfaces strengths, watch items, and failing metrics
- Generates an AI-written operational assessment formatted for a leadership
  business review
- Saves output as a formatted `.txt` report and a structured `.json` file

---

## Metrics & Benchmarks

| Metric | Benchmark | Weight |
|---|---|---|
| SLA Adherence | ≥ 95% | 20% |
| Quality Score | ≥ 90% | 20% |
| First Contact Resolution | ≥ 80% | 15% |
| CSAT Score | ≥ 4.2 / 5.0 | 15% |
| NPS | ≥ 30 | 10% |
| Escalation Rate | ≤ 5% | 10% |
| Time to Touch | ≤ 300 seconds | 10% |
| Ticket Volume | Informational | — |

Benchmarks reflect P90 performance standards used in offshore BPO vendor
management. Each metric is scored 0–100 relative to its benchmark and
classified as Pass (≥ 95), Watch (80–94), or Fail (< 80).

---

## Vendor Classification

| Classification | Composite Score |
|---|---|
| Preferred | ≥ 90 |
| Standard | 75–89 |
| Blacklist | < 75 |

---

## Sample Output
============================================================
VENDOR PERFORMANCE SCORECARD
Accenture Philippines  |  Philippines
Review Period: Apr 09, 2026 – Jun 08, 2026
Generated: 2026-06-08 18:11
METRIC SCORECARD
Metric                        Actual     Benchmark  Score

[+] SLA Adherence             92.4%      95.0%      97.3/100  ██████████
[+] Quality Score             88.5%      90.0%      98.3/100  ██████████
[+] First Contact Resolution  76.0%      80.0%      95.0/100  ██████████
[+] CSAT Score                4.1/5      4.2/5      97.6/100  ██████████
[~] NPS                       28.0       30.0       93.3/100  █████████░
[!] Escalation Rate           6.3%       5.0%       79.4/100  ████████░░
[~] Time to Touch             340.0 sec  300.0 sec  88.2/100  █████████░
[ ] Ticket Volume             4200       —          —
COMPOSITE SCORE:    94.1/100
CLASSIFICATION:     PREFERRED
============================================================
Legend: [+] Pass  [~] Watch  [!] Fail

---

## Setup

**Requirements**
- Python 3.8+
- An Anthropic API key ([get one here](https://console.anthropic.com))

**Installation**

Clone the repository:
```bash
git clone https://github.com/jamccallay/vendor-scorecard.git
cd vendor-scorecard
```

Create and activate a virtual environment:
```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux
```

Install dependencies:
```bash
pip install -r requirements.txt
```

Create a `.env` file in the project root:
ANTHROPIC_API_KEY=your-api-key-here

---

## Usage

```bash
python scorecard.py
```

The tool will prompt you to enter the vendor name, region, and all eight
performance metrics for the 60-day review period. It will then score each
metric, calculate the composite, generate the Claude assessment, print the
full report, and save output to the `/output` folder.

---

## Output Files

Each run saves two files to `/output`:

- `{vendor_name}_{timestamp}.txt` — formatted scorecard for leadership review
- `{vendor_name}_{timestamp}.json` — structured data for logging or tracking

The JSON output is designed to support downstream use cases such as tracking
vendor performance trends over time, comparing multiple vendors side by side,
or building a vendor performance dashboard.

---

## Why Claude

The scoring math classifies the vendor. Claude writes the assessment — surfacing
the operational significance of each metric, framing risks in language appropriate
for a leadership audience, and closing with a clear recommendation. The AI layer
replaces the manual narrative drafting that typically takes the longest in a
vendor business review.

---

## Roadmap

- Multi-vendor comparison mode — score multiple vendors and rank side by side
- Trend tracking — compare current period against prior 60-day scores
- Configurable benchmarks via config file
- Excel export with formatted scorecard tabs
- Email-ready summary output for vendor-facing communication

---

## About

Built by **Joseph McCallay**, Senior Operations Manager with experience managing
offshore BPO vendor relationships in the Philippines and Mexico, including monthly
business reviews, performance improvement plans, and vendor escalation management.

[LinkedIn](https://www.linkedin.com/in/jamccallay) ·
[GitHub](https://github.com/jamccallay)