"""
AI Employee Processor
Implements the workflow defined in AI_Employee_Vault/BRONZE_PROCESS_PROMPT.md.
Follows all rules in AI_Employee_Vault/Company_Handbook.md.
"""

import shutil
from datetime import datetime
from pathlib import Path

# ── Vault paths ──────────────────────────────────────────────────────────────
VAULT = Path("AI_Employee_Vault")
NEEDS_ACTION = VAULT / "Needs_Action"
PLANS = VAULT / "Plans"
DONE = VAULT / "Done"
PENDING_APPROVAL = VAULT / "Pending_Approval"
LOGS = VAULT / "Logs"
DASHBOARD = VAULT / "Dashboard.md"

# ── Sensitive task detection ──────────────────────────────────────────────────
# Three named categories — any match routes the file to Pending_Approval.

SENSITIVE_CATEGORIES = {
    "Money / Financial": [
        "payment", "invoice", "salary", "budget", "transfer", "refund",
        "bank", "financial", "expense", "cost", "price", "fee", "revenue",
        "profit", "tax", "bill", "charge", "wire", "fund", "reimburse",
    ],
    "External Communication": [
        "email", "send", "message", "notify", "contact", "reply", "forward",
        "external", "client", "customer", "vendor", "broadcast", "newsletter",
        "announcement", "press release", "outreach", "mail", "dm", "slack",
    ],
    "Sensitive Data": [
        "password", "secret", "confidential", "private", "ssn", "personal",
        "credential", "token", "api key", "sensitive", "restricted", "classified",
        "hipaa", "gdpr", "pii", "social security", "passport", "id number",
        "credit card", "bank account", "medical", "health record",
    ],
}


# ── Logging ───────────────────────────────────────────────────────────────────

def get_log_path() -> Path:
    """Return today's log file path (Logs/YYYY-MM-DD.md). Auto-creates if missing."""
    today = datetime.now().strftime("%Y-%m-%d")
    log_path = LOGS / f"{today}.md"

    if not log_path.exists():
        log_path.write_text(f"# Log — {today}\n\n", encoding="utf-8")

    return log_path


def append_log(file_name: str, action: str, status: str, reason: str = "—") -> None:
    """
    Append one structured entry to today's log.
    Never overwrites — always opens in append mode.

    Entry format:
    ## Entry — HH:MM:SS
    | Field     | Value  |
    ...
    """
    log_path = get_log_path()
    timestamp = datetime.now().strftime("%H:%M:%S")

    entry = (
        f"\n## Entry — {timestamp}\n\n"
        f"| Field      | Value                                     |\n"
        f"|------------|-------------------------------------------|\n"
        f"| Time       | {timestamp:<41} |\n"
        f"| File Name  | {file_name:<41} |\n"
        f"| Action     | {action:<41} |\n"
        f"| Status     | {status:<41} |\n"
        f"| Reason     | {reason:<41} |\n"
    )

    with log_path.open("a", encoding="utf-8") as f:
        f.write(entry)

    print(f"  [LOG] Appended entry to {log_path.name}")


# ── Dashboard ─────────────────────────────────────────────────────────────────

def update_dashboard(activity_line: str) -> None:
    """Append a new line under '## Recent Activity' in Dashboard.md."""
    content = DASHBOARD.read_text(encoding="utf-8")
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    new_line = f"- {timestamp} | {activity_line}"
    updated = content.replace(
        "## Recent Activity",
        f"## Recent Activity\n{new_line}",
        1,
    )
    DASHBOARD.write_text(updated, encoding="utf-8")


# ── Plan creation ─────────────────────────────────────────────────────────────

def create_plan(source_file: Path, content: str, flagged_categories: list[str]) -> Path:
    """Create PLAN_<filename>.md in the Plans folder."""
    plan_name = f"PLAN_{source_file.name}.md"
    plan_path = PLANS / plan_name
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if flagged_categories:
        flag_lines = "\n".join(f"  - {cat}" for cat in flagged_categories)
        routing_note = (
            f"## Sensitive Flags Detected\n"
            f"**This file was routed to Pending_Approval.**\n\n"
            f"Triggered categories:\n{flag_lines}\n\n"
            f"Action required: Human review before execution.\n\n"
        )
        planned_actions = (
            f"## Planned Actions\n"
            f"1. File flagged automatically — do NOT execute without approval.\n"
            f"2. Await human review in Pending_Approval folder.\n"
            f"3. Upon approval, move to Approved and re-queue.\n"
            f"4. Upon rejection, move to Rejected and log reason.\n"
        )
    else:
        routing_note = ""
        planned_actions = (
            f"## Planned Actions\n"
            f"1. Read and understand the task in the file.\n"
            f"2. No sensitive flags detected — cleared for execution.\n"
            f"3. Execute task and move to Done.\n"
            f"4. Log result and update Dashboard.\n"
        )

    plan_content = (
        f"# Plan — {source_file.name}\n\n"
        f"**Created:** {timestamp}\n\n"
        f"## Source File\n"
        f"- Original: `Needs_Action/{source_file.name}`\n\n"
        f"{routing_note}"
        f"## File Contents\n"
        f"```\n{content.strip()}\n```\n\n"
        f"{planned_actions}"
    )

    plan_path.write_text(plan_content, encoding="utf-8")
    return plan_path


# ── Sensitive flag detection ──────────────────────────────────────────────────

def detect_sensitive_flags(content: str) -> list[str]:
    """
    Scan file content against all three sensitive categories.
    Returns a list of category names that matched (empty = safe to execute).
    """
    lower = content.lower()
    triggered = []
    for category, keywords in SENSITIVE_CATEGORIES.items():
        if any(keyword in lower for keyword in keywords):
            triggered.append(category)
    return triggered


# ── Core workflow ─────────────────────────────────────────────────────────────

def process_file(file_path: Path) -> None:
    """Process a single file from Needs_Action per the BRONZE workflow."""
    print(f"\n[PROCESSING] {file_path.name}")

    # Step 1 — Read the file
    content = file_path.read_text(encoding="utf-8")
    print(f"  [READ]  {file_path.name} ({len(content)} chars)")

    # Step 2 — Detect sensitive flags before creating plan or routing
    flagged = detect_sensitive_flags(content)

    if flagged:
        reason = ", ".join(flagged)
        print(f"  [FLAG]  Sensitive categories detected: {reason}")
    else:
        reason = "—"
        print(f"  [FLAG]  No sensitive flags — cleared for Done")

    # Step 3 — Create plan (includes flag info)
    plan_path = create_plan(file_path, content, flagged)
    print(f"  [PLAN]  Created: {plan_path.name}")
    append_log(file_path.name, f"Plan created: {plan_path.name}", "In Progress", reason)

    # Step 4 — Route based on flags
    if flagged:
        destination = PENDING_APPROVAL / file_path.name
        status = "Pending Approval"
        action = "Moved to Pending_Approval — sensitive content detected"
        dashboard_note = f"FLAGGED '{file_path.name}' → Pending Approval | Reason: {reason}"
    else:
        destination = DONE / file_path.name
        status = "Completed"
        action = "Moved to Done — no sensitive flags"
        dashboard_note = f"Processed '{file_path.name}' → Completed"

    # Step 5 — Copy (never delete original per Rule 2)
    shutil.copy2(file_path, destination)
    print(f"  [MOVE]  Copied to: {destination.parent.name}/{destination.name}")

    # Step 6 — Log the final outcome with reason
    append_log(file_path.name, action, status, reason)

    # Step 7 — Update Dashboard
    update_dashboard(dashboard_note)
    print(f"  [DASH]  Dashboard updated")


def run_workflow() -> None:
    """Main entry point — scan Needs_Action and process every file found."""
    # Ensure all folders exist
    for folder in [NEEDS_ACTION, PLANS, DONE, PENDING_APPROVAL, LOGS]:
        folder.mkdir(parents=True, exist_ok=True)

    print("=" * 55)
    print(" AI Employee Processor — Workflow Started")
    print("=" * 55)

    files = [f for f in NEEDS_ACTION.iterdir() if f.is_file()]

    if not files:
        print("\n[SCAN] Needs_Action is empty — nothing to process.")
        append_log("—", "Scanned Needs_Action folder", "Completed")
        update_dashboard("Workflow ran — Needs_Action was empty")
    else:
        print(f"\n[SCAN] Found {len(files)} file(s) to process.")
        for file_path in files:
            process_file(file_path)

    print("\n" + "=" * 55)
    print(" Workflow Finished. All actions logged.")
    print("=" * 55)


if __name__ == "__main__":
    run_workflow()
