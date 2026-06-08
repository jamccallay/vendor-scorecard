import os
import json
from datetime import datetime, timedelta
from tabulate import tabulate
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()
client = Anthropic()

# ── Benchmarks ───────────────────────────────────────────────────────────────

BENCHMARKS = {
    "sla_adherence":    {"target": 95.0,  "unit": "%",       "higher_is_better": True},
    "csat":             {"target": 4.2,   "unit": "/5",      "higher_is_better": True},
    "nps":              {"target": 30.0,  "unit": "",        "higher_is_better": True},
    "quality_score":    {"target": 90.0,  "unit": "%",       "higher_is_better": True},
    "escalation_rate":  {"target": 5.0,   "unit": "%",       "higher_is_better": False},
    "fcr":              {"target": 80.0,  "unit": "%",       "higher_is_better": True},
    "time_to_touch":    {"target": 300.0, "unit": " sec",    "higher_is_better": False},
    "ticket_volume":    {"target": None,  "unit": " tickets","higher_is_better": None},
}

WEIGHTS = {
    "sla_adherence":   0.20,
    "quality_score":   0.20,
    "fcr":             0.15,
    "csat":            0.15,
    "nps":             0.10,
    "escalation_rate": 0.10,
    "time_to_touch":   0.10,
    "ticket_volume":   0.00,
}

METRIC_LABELS = {
    "sla_adherence":   "SLA Adherence",
    "csat":            "CSAT Score",
    "nps":             "NPS",
    "quality_score":   "Quality Score",
    "escalation_rate": "Escalation Rate",
    "fcr":             "First Contact Resolution",
    "time_to_touch":   "Time to Touch",
    "ticket_volume":   "Ticket Volume",
}

# ── Scoring ──────────────────────────────────────────────────────────────────

def score_metric(key, value):
    """
    Score a single metric 0-100 relative to its benchmark.
    Returns (score, status) where status is PASS, WATCH, or FAIL.
    """
    bench = BENCHMARKS[key]
    if bench["target"] is None:
        return None, "INFO"

    target = bench["target"]
    higher = bench["higher_is_better"]

    if higher:
        ratio = value / target
    else:
        ratio = target / value if value > 0 else 0

    score = min(100, ratio * 100)

    if score >= 95:
        status = "PASS"
    elif score >= 80:
        status = "WATCH"
    else:
        status = "FAIL"

    return round(score, 1), status


def calculate_composite(metric_scores):
    """Weighted composite score across all scored metrics."""
    total_weight = 0
    weighted_sum = 0
    for key, (score, status) in metric_scores.items():
        if score is None:
            continue
        w = WEIGHTS.get(key, 0)
        weighted_sum += score * w
        total_weight += w
    if total_weight == 0:
        return 0
    return round(weighted_sum / total_weight, 1)


def classify_vendor(composite_score):
    """Classify vendor based on composite score."""
    if composite_score >= 90:
        return "PREFERRED"
    elif composite_score >= 75:
        return "STANDARD"
    else:
        return "BLACKLIST"


# ── Input helpers ─────────────────────────────────────────────────────────────

def get_float(prompt):
    while True:
        val = input(prompt).strip()
        try:
            return float(val)
        except ValueError:
            print("  Please enter a number.")


def get_str(prompt):
    while True:
        val = input(prompt).strip()
        if val:
            return val
        print("  This field is required.")


def collect_inputs():
    """Collect vendor name, review period, and all metrics from the user."""
    print("\nVENDOR INFORMATION")
    print("─" * 45)
    vendor_name = get_str("  Vendor name: ")
    region = get_str("  Region (e.g. Philippines, Mexico): ")

    review_end = datetime.today()
    review_start = review_end - timedelta(days=60)
    period = f"{review_start.strftime('%b %d, %Y')} – {review_end.strftime('%b %d, %Y')}"

    print(f"\n  Review period: {period} (60-day rolling)")

    print("\nPERFORMANCE METRICS")
    print("─" * 45)
    print("  Enter values for the 60-day review period.\n")

    metrics = {}
    metrics["sla_adherence"]   = get_float("  SLA Adherence % (e.g. 94.2): ")
    metrics["csat"]            = get_float("  CSAT Score (1.0–5.0): ")
    metrics["nps"]             = get_float("  NPS (-100 to 100): ")
    metrics["quality_score"]   = get_float("  Quality Score % (e.g. 88.5): ")
    metrics["escalation_rate"] = get_float("  Escalation Rate % (e.g. 6.1): ")
    metrics["fcr"]             = get_float("  First Contact Resolution % (e.g. 78.0): ")
    metrics["time_to_touch"]   = get_float("  Time to Touch in seconds (e.g. 340): ")
    metrics["ticket_volume"]   = get_float("  Total Ticket Volume (e.g. 4200): ")

    return vendor_name, region, period, metrics


# ── Report formatting ─────────────────────────────────────────────────────────

STATUS_ICON = {
    "PASS":  "+",
    "WATCH": "~",
    "FAIL":  "!",
    "INFO":  " ",
}


def format_report(vendor_name, region, period, metrics, metric_scores,
                  composite, classification, interpretation):
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = []

    lines.append("=" * 60)
    lines.append("  VENDOR PERFORMANCE SCORECARD")
    lines.append(f"  {vendor_name}  |  {region}")
    lines.append(f"  Review Period: {period}")
    lines.append(f"  Generated: {now}")
    lines.append("=" * 60)

    # Metric table
    lines.append("")
    lines.append("METRIC SCORECARD")
    lines.append("─" * 60)

    table_rows = []
    for key in METRICS_ORDER:
        label = METRIC_LABELS[key]
        value = metrics[key]
        bench = BENCHMARKS[key]
        score, status = metric_scores[key]
        icon = STATUS_ICON[status]

        unit = bench["unit"]
        target = bench["target"]

        if key == "ticket_volume":
            target_str = "—"
            score_str = "—"
        else:
            target_str = f"{target}{unit}"
            score_str = f"{score}/100"

        value_str = f"{value}{unit}"

        bar = ""
        if score is not None:
            filled = round(score / 10)
            bar = "█" * filled + "░" * (10 - filled)

        table_rows.append([
            f"[{icon}] {label}",
            value_str,
            target_str,
            score_str,
            bar,
        ])

    lines.append(tabulate(
        table_rows,
        headers=["Metric", "Actual", "Benchmark", "Score", ""],
        tablefmt="simple"
    ))

    # Composite
    lines.append("")
    lines.append("─" * 60)
    lines.append(f"  COMPOSITE SCORE:    {composite}/100")
    lines.append(f"  CLASSIFICATION:     {classification}")
    lines.append("─" * 60)

    # Strengths and risks
    strengths = [k for k, (s, st) in metric_scores.items() if st == "PASS" and k != "ticket_volume"]
    risks = [k for k, (s, st) in metric_scores.items() if st == "FAIL"]
    watches = [k for k, (s, st) in metric_scores.items() if st == "WATCH"]

    lines.append("")
    lines.append("STRENGTHS")
    lines.append("─" * 60)
    if strengths:
        for k in strengths:
            lines.append(f"  + {METRIC_LABELS[k]}: {metrics[k]}{BENCHMARKS[k]['unit']} "
                         f"(benchmark: {BENCHMARKS[k]['target']}{BENCHMARKS[k]['unit']})")
    else:
        lines.append("  No metrics above benchmark.")

    lines.append("")
    lines.append("RISKS & WATCH ITEMS")
    lines.append("─" * 60)
    if risks:
        for k in risks:
            lines.append(f"  ! {METRIC_LABELS[k]}: {metrics[k]}{BENCHMARKS[k]['unit']} "
                         f"(benchmark: {BENCHMARKS[k]['target']}{BENCHMARKS[k]['unit']})")
    if watches:
        for k in watches:
            lines.append(f"  ~ {METRIC_LABELS[k]}: {metrics[k]}{BENCHMARKS[k]['unit']} "
                         f"(benchmark: {BENCHMARKS[k]['target']}{BENCHMARKS[k]['unit']})")
    if not risks and not watches:
        lines.append("  No risks or watch items.")

    # Claude interpretation
    lines.append("")
    lines.append("OPERATIONAL ASSESSMENT")
    lines.append("─" * 60)
    lines.append(interpretation)

    lines.append("")
    lines.append("=" * 60)
    lines.append("  Legend: [+] Pass  [~] Watch  [!] Fail")
    lines.append("=" * 60)

    return "\n".join(lines)


METRICS_ORDER = [
    "sla_adherence",
    "quality_score",
    "fcr",
    "csat",
    "nps",
    "escalation_rate",
    "time_to_touch",
    "ticket_volume",
]


# ── Claude interpretation ─────────────────────────────────────────────────────

def get_interpretation(vendor_name, region, period, metrics,
                       metric_scores, composite, classification):
    strengths = [METRIC_LABELS[k] for k, (s, st) in metric_scores.items()
                 if st == "PASS" and k != "ticket_volume"]
    risks = [METRIC_LABELS[k] for k, (s, st) in metric_scores.items()
             if st == "FAIL"]
    watches = [METRIC_LABELS[k] for k, (s, st) in metric_scores.items()
               if st == "WATCH"]

    metric_lines = "\n".join([
        f"  {METRIC_LABELS[k]}: {metrics[k]}{BENCHMARKS[k]['unit']} "
        f"(benchmark: {BENCHMARKS[k]['target']}{BENCHMARKS[k]['unit']})"
        for k in METRICS_ORDER
    ])

    prompt = f"""You are a vendor performance analyst writing a section of a formal business review
that will be presented to senior operations leadership.

Vendor: {vendor_name}
Region: {region}
Review Period: {period} (60-day rolling)
Composite Score: {composite}/100
Classification: {classification}

Performance metrics:
{metric_lines}

Strengths: {', '.join(strengths) if strengths else 'None'}
Watch items: {', '.join(watches) if watches else 'None'}
Failing metrics: {', '.join(risks) if risks else 'None'}

Write a 3-4 paragraph operational assessment that:
1. Opens with a direct statement of the vendor's overall standing
2. Calls out specific strengths with context on why they matter operationally
3. Addresses risks or watch items with directness — do not soften failures
4. Closes with a clear recommendation consistent with the classification

Write in a professional but direct tone appropriate for a senior leadership business review.
Do not use bullet points. Do not use headers. Write in plain paragraphs."""

    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
        timeout=30.0
    )
    return message.content[0].text


# ── Save outputs ──────────────────────────────────────────────────────────────

def save_outputs(vendor_name, report, data):
    os.makedirs("output", exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_name = vendor_name.lower().replace(" ", "_")

    txt_path = f"output/{safe_name}_{timestamp}.txt"
    json_path = f"output/{safe_name}_{timestamp}.json"

    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(report)

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    print(f"\nFiles saved:")
    print(f"  {txt_path}")
    print(f"  {json_path}")


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("\n" + "=" * 60)
    print("  VENDOR PERFORMANCE SCORECARD GENERATOR")
    print("  60-Day Rolling Review")
    print("=" * 60)

    vendor_name, region, period, metrics = collect_inputs()

    print("\nScoring metrics...")
    metric_scores = {k: score_metric(k, v) for k, v in metrics.items()}
    composite = calculate_composite(metric_scores)
    classification = classify_vendor(composite)

    print("Generating assessment...")
    interpretation = get_interpretation(
        vendor_name, region, period, metrics,
        metric_scores, composite, classification
    )

    report = format_report(
        vendor_name, region, period, metrics,
        metric_scores, composite, classification, interpretation
    )

    print("\n" + report)

    data = {
        "vendor_name": vendor_name,
        "region": region,
        "period": period,
        "metrics": metrics,
        "scores": {k: {"score": s, "status": st} for k, (s, st) in metric_scores.items()},
        "composite_score": composite,
        "classification": classification,
        "generated": datetime.now().isoformat()
    }

    save_outputs(vendor_name, report, data)


if __name__ == "__main__":
    main()