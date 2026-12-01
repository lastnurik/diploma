from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "planning" / "AI-GameGen-Product-Backlog.xlsx"

HEADERS = [
    "Order", "Task key", "YouTrack ID", "Title", "Module", "Assignee", "Phase",
    "Priority", "Ideal days", "Remaining days", "Dependencies", "Objective",
    "Acceptance criteria", "Evidence", "Out of scope", "YouTrack action",
]

TASKS = [
    (1, "T01", "GAMEGEN-16", "Review and baseline Game Spec v0.1.0", "AI / Shared contract",
     "Yessengeldi Nurgeldi", "Foundation", "Critical", 2, 1, "—",
     "Baseline the implemented Game Spec v0.1.0 as the common contract for AI, backend, and frontend.",
     "All three owners reproduce the contract tests and confirm that the schema can be generated, stored unchanged, validated, and interpreted by the browser runtime.",
     "Shared commit or PR; contract test run; approval from all three module owners.",
     "Semantic solver, AI generation, backend API, and browser runtime.",
     "Rewrite title/description; preserve historical Ideal days = 2; keep Open until team review."),
    (2, "T02", "GAMEGEN-23", "Define the story API and AI worker contracts", "Backend / Platform",
     "Zhaksylyk Aldiyar", "Foundation", "High", 1, 1, "—",
     "Give frontend, backend, and AI stable message shapes so they can work independently with fixtures and stubs.",
     "Versioned contracts and examples exist for story submission, queued, ready, failed, and unverified outcomes; Almadi and Nurgeldi can build without a live backend or model.",
     "Versioned API/worker schemas and reviewed mock payloads.",
     "Database implementation, model calls, browser runtime, accounts, and production queue.",
     "Create and assign to Aldiyar."),
    (3, "T03", "GAMEGEN-17", "Validate Game Spec structure and gameplay references", "AI / Validation",
     "Yessengeldi Nurgeldi", "Build", "Critical", 2, 2, "T01",
     "Reject structurally valid-looking games that violate the shared gameplay rules.",
     "Lighthouse Key passes; invalid maps, coordinates, IDs, targets, flags, item rules, and initial endings fail deterministically with stable internal codes.",
     "Positive fixture test and focused negative tests for every semantic rule.",
     "Winning-path search, model integration, API persistence, and browser rendering.",
     "Rewrite; assign to Nurgeldi; keep dependency on GAMEGEN-16."),
    (4, "T04", "GAMEGEN-20", "Build the browser runtime and complete Lighthouse Key", "Frontend / Runtime",
     "Almadi Madiuly", "Build", "High", 3, 3, "T01",
     "Prove that the browser interprets the shared contract instead of running a hard-coded game.",
     "Lighthouse Key is playable to win; the door cannot open early; a small fixture covers choose, lose, and restart; malformed input produces a controlled error.",
     "Browser walkthrough and runtime checks using committed fixtures.",
     "Live API, AI generation, external assets, editor, accounts, and catalogue.",
     "Rewrite; assign to Almadi; keep dependency on GAMEGEN-16."),
    (5, "T05", "GAMEGEN-19", "Implement story submission and job status with an AI stub", "Backend / Platform",
     "Zhaksylyk Aldiyar", "Build", "High", 3, 3, "T02",
     "Provide a real backend lifecycle before the real AI worker is ready.",
     "Invalid input creates no job; one idempotency key creates no duplicate; reload returns the same state; deliberate regeneration uses a new version/job; stub ready is limited to an explicit test/demo mode and trusted fixture.",
     "Backend integration tests for input, idempotency, persistence, transitions, reload, and regeneration.",
     "Real worker, production broker, public publishing, accounts, and catalogue.",
     "Rewrite; assign to Aldiyar; replace dependency on GAMEGEN-16 with GAMEGEN-23."),
    (6, "T06", "GAMEGEN-24", "Prove a reachable winning ending within the search limit", "AI / Validation",
     "Yessengeldi Nurgeldi", "Build", "Critical", 2, 2, "T03",
     "Separate schema validity from actual winnability.",
     "Tests cover Lighthouse Key, a valid but unsolvable game, search-limit/unverified, lose-before-win precedence, and at least one state-changing action in every accepted winning trace.",
     "Automated solver tests and a reproducible Lighthouse winning witness.",
     "Model generation, browser playback, backend publication, and narrative-fidelity judgment.",
     "Create; assign to Nurgeldi; depend on GAMEGEN-17."),
    (7, "T07", "GAMEGEN-18", "Generate one validated playable spec from a real story", "AI / Generation",
     "Yessengeldi Nurgeldi", "Build", "Critical", 3, 3, "T02, T06",
     "Turn a real story into a contract-compliant and provably winnable game specification.",
     "A real C02 Museum Clue run preserves premise and essential actions and yields a valid spec plus winning trace; provider failure and unrepairable output return safe codes.",
     "Recorded provider/model/config, corpus ID, artifact hash, validation result, winning trace, and failure tests without secrets.",
     "Batch benchmark, new mechanics, API persistence, and browser UI.",
     "Rewrite; assign to Nurgeldi; depend on GAMEGEN-23 and GAMEGEN-24."),
    (8, "T08", "GAMEGEN-21", "Build the story submission, progress, and Play flow", "Frontend / UX",
     "Almadi Madiuly", "Build", "High", 3, 3, "T02, T04",
     "Complete the author-facing flow against stable API examples before live integration.",
     "Mocks cover pending, ready, and failed; Play exists only for ready; missing/invalid artifacts show an error; the exact selected version reaches the runtime.",
     "UI checks using published API examples and committed game fixtures.",
     "Live worker integration, catalogue, accounts, editor, payments, and public sharing.",
     "Rewrite; assign to Almadi; depend on GAMEGEN-23 and GAMEGEN-20."),
    (9, "T09", "GAMEGEN-25", "Wire the real AI worker and publish only validated artifacts", "Backend / Platform",
     "Zhaksylyk Aldiyar", "Connect", "Critical", 2, 2, "T05, T07",
     "Replace the backend stub with the real AI path without weakening the validation gate.",
     "Invalid, unreachable, unverified, mismatched, or failed results are never playable; duplicate delivery cannot publish twice; artifact, version, job, and hash match; one real request succeeds.",
     "Backend integration tests and one recorded real-worker request with secrets removed.",
     "Production broker, public deployment, accounts, catalogue, analytics, and billing.",
     "Create; assign to Aldiyar; depend on GAMEGEN-19 and GAMEGEN-18."),
    (10, "T10", "GAMEGEN-22", "Demonstrate the full story-to-playable-game slice", "Backend / Integration",
     "Zhaksylyk Aldiyar", "Demonstrate", "Critical", 2, 2, "T08, T09",
     "Prove the complete product loop at one recorded revision.",
     "A second member follows the runbook: C02 form submission → real AI → validation → exact artifact → browser actions → ending. A deterministic failed case exposes no Play action.",
     "Runbook, fixed commit, end-to-end trace, browser walkthrough, and one recorded failure case.",
     "Large evaluation, production deployment, new mechanics, accounts, payments, and public sharing.",
     "Rewrite; Aldiyar owns integration; depend on GAMEGEN-21 and GAMEGEN-25."),
]

EDGES = [
    ("T01", "T03", "Contract before semantic validation"),
    ("T01", "T04", "Contract before runtime"),
    ("T02", "T05", "API contract before backend implementation"),
    ("T03", "T06", "Semantic validation before reachability"),
    ("T02", "T07", "Worker contract before real generation"),
    ("T06", "T07", "Reachability gate before generation succeeds"),
    ("T02", "T08", "API examples before UI flow"),
    ("T04", "T08", "Runtime before Play flow"),
    ("T05", "T09", "Backend lifecycle before real worker"),
    ("T07", "T09", "Real generation before publishing integration"),
    ("T08", "T10", "Frontend flow before demonstration"),
    ("T09", "T10", "Validated publishing before demonstration"),
]

MIGRATION = [
    ("GAMEGEN-1–15", "Keep in backlog", "Historical detailed plan; do not delete or add to the current sprint."),
    ("GAMEGEN-16", "Rewrite", "Keep ID and historical 2-day estimate; team review/baseline; do not mark done before approval."),
    ("GAMEGEN-17", "Rewrite", "Nurgeldi: semantic validation; keep dependency on GAMEGEN-16."),
    ("GAMEGEN-18", "Rewrite", "Nurgeldi: real generation after API contract and reachability."),
    ("GAMEGEN-19", "Rewrite", "Aldiyar: submission/status backend with explicit AI stub; depend on GAMEGEN-23."),
    ("GAMEGEN-20", "Rewrite", "Almadi: browser runtime from committed fixture; keep dependency on GAMEGEN-16."),
    ("GAMEGEN-21", "Rewrite", "Almadi: UI flow against mocks and runtime; depend on GAMEGEN-23 and GAMEGEN-20."),
    ("GAMEGEN-22", "Rewrite", "Aldiyar owns integration; depend on GAMEGEN-21 and GAMEGEN-25."),
    ("GAMEGEN-23", "Created", "Aldiyar; allows independent module work."),
    ("GAMEGEN-24", "Created", "Nurgeldi; separates valid shape from winnability."),
    ("GAMEGEN-25", "Created", "Aldiyar; protects ready/playable when replacing the stub."),
]

HEADER_FILL = PatternFill("solid", fgColor="1F4E78")
HEADER_FONT = Font(color="FFFFFF", bold=True)
LIGHT_BLUE = PatternFill("solid", fgColor="D9EAF7")
THIN = Side(style="thin", color="C8CDD2")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
ROLE_FILLS = {
    "AI": PatternFill("solid", fgColor="EADCF8"),
    "Backend": PatternFill("solid", fgColor="D9EAF7"),
    "Frontend": PatternFill("solid", fgColor="DDF2E1"),
}


def style_table(ws, widths, row_height=54):
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    ws.sheet_view.showGridLines = False
    for cell in ws[1]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BORDER
    ws.row_dimensions[1].height = 34
    for row in range(2, ws.max_row + 1):
        ws.row_dimensions[row].height = row_height
        for cell in ws[row]:
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            cell.border = BORDER
    for index, width in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(index)].width = width


def configure_print(ws, repeat_rows="1:1"):
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_title_rows = repeat_rows
    ws.page_margins.left = 0.2
    ws.page_margins.right = 0.2
    ws.page_margins.top = 0.3
    ws.page_margins.bottom = 0.3


def build():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook()
    summary = wb.active
    summary.title = "Team Summary"
    summary.sheet_view.showGridLines = False
    summary["A1"] = "AI GameGen — playable vertical slice"
    summary["A1"].font = Font(size=18, bold=True, color="1F4E78")
    summary.merge_cells("A1:B1")
    summary_rows = [
        ("Target", "One real story becomes a validated browser game with meaningful actions and a reachable ending."),
        ("Scope boundary", "Local or access-controlled demonstration. Accounts, public access, catalogue, payments, analytics, production broker, broad mechanics, and full benchmark stay in later backlog."),
        ("Start now", "Nurgeldi reviews GAMEGEN-16; Aldiyar defines GAMEGEN-23; Almadi loads the committed fixture and starts GAMEGEN-20 after confirming the format."),
        ("Parallel-work rule", "Use the committed game fixture and versioned API mocks. Backend and frontend must not wait for a live model."),
        ("Total ideal days", "=SUM(Backlog!I2:I11)"),
        ("Total remaining days", "=SUM(Backlog!J2:J11)"),
    ]
    summary["A2"] = "Topic"
    summary["B2"] = "Decision"
    for row in summary_rows:
        summary.append(row)
    summary.freeze_panes = "A3"
    for cell in summary[2]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BORDER
    summary.row_dimensions[2].height = 34
    for row in range(3, summary.max_row + 1):
        summary.row_dimensions[row].height = 58
        for cell in summary[row]:
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            cell.border = BORDER
        summary.cell(row, 1).fill = LIGHT_BLUE
        summary.cell(row, 1).font = Font(bold=True)
    summary.column_dimensions["A"].width = 28
    summary.column_dimensions["B"].width = 120
    configure_print(summary, "1:2")

    ws = wb.create_sheet("Backlog")
    ws.append(HEADERS)
    for task in TASKS:
        ws.append(task)
    style_table(ws, [7, 10, 20, 48, 23, 25, 14, 12, 12, 14, 18, 45, 72, 58, 55, 58], 105)
    for row in range(2, ws.max_row + 1):
        role = ws.cell(row, 5).value.split(" /", 1)[0]
        fill = ROLE_FILLS[role]
        for col in range(1, 12):
            ws.cell(row, col).fill = fill
    configure_print(ws)

    deps = wb.create_sheet("Dependencies")
    deps.append(["Predecessor", "Successor", "Reason"])
    for edge in EDGES:
        deps.append(edge)
    style_table(deps, [18, 18, 90], 38)
    configure_print(deps)

    migration = wb.create_sheet("YouTrack Migration")
    migration.append(["Issue", "Action", "Rule"])
    for item in MIGRATION:
        migration.append(item)
    style_table(migration, [24, 20, 110], 54)
    configure_print(migration)

    roles = wb.create_sheet("Role Guide")
    roles.append(["Owner", "Module", "Responsibility", "Sequence", "Remaining days"])
    roles.append(["Yessengeldi Nurgeldi", "AI", "Game generation, semantic validation, and reachable-ending proof.", "T01 → T03 → T06 → T07", 8])
    roles.append(["Zhaksylyk Aldiyar", "Backend / Platform", "API/worker contracts, job lifecycle, validated artifact publication, and integration.", "T02 → T05 → T09 → T10", 8])
    roles.append(["Almadi Madiuly", "Frontend / Runtime", "Browser interpreter and story/progress/Play experience.", "T04 → T08", 6])
    style_table(roles, [28, 24, 78, 32, 18], 58)
    configure_print(roles)

    usage = wb.create_sheet("How to Use")
    usage.append(["Topic", "Rule"])
    usage_rows = [
        ("Source of truth", "Update this workbook before changing the corresponding YouTrack tasks."),
        ("Estimates", "Ideal days are total effort. Remaining days are planning values; GAMEGEN-16 keeps 2 historical days with 1 day left for team review."),
        ("Dependencies", "T01–T10 are stable workbook keys; the matching GAMEGEN-16–25 IDs are already recorded in the Backlog sheet."),
        ("Definition of ready", "Inputs are committed or represented by versioned fixtures/mocks, and acceptance criteria can be tested."),
        ("Definition of done", "The listed evidence exists, tests pass, and significant failure cases are checked."),
        ("Sprint migration", "Keep GAMEGEN-1–15 in backlog. Do not change sprint dates or Gantt dates in this migration."),
        ("Real AI", "Provider access is required only for GAMEGEN-18 and the successful GAMEGEN-22 path. Earlier work remains testable locally."),
    ]
    for row in usage_rows:
        usage.append(row)
    style_table(usage, [28, 115], 60)
    configure_print(usage)

    wb.calculation.fullCalcOnLoad = True
    wb.calculation.forceFullCalc = True
    wb.calculation.calcMode = "auto"
    wb.save(OUTPUT)

    check = load_workbook(OUTPUT, data_only=False)
    assert check.sheetnames == ["Team Summary", "Backlog", "Dependencies", "YouTrack Migration", "Role Guide", "How to Use"]
    assert check["Backlog"].max_row == 11
    assert check["Team Summary"]["B7"].value == "=SUM(Backlog!I2:I11)"
    assert check["Team Summary"]["B8"].value == "=SUM(Backlog!J2:J11)"
    assert sum(task[8] for task in TASKS) == 23
    assert sum(task[9] for task in TASKS) == 22
    print(OUTPUT)


if __name__ == "__main__":
    build()
