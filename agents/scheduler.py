"""
GoMax agent scheduler — mirrors agents.yml cron schedules.
Runs inside Railway alongside the FastAPI backend.
Requires: CLAUDE_CODE_OAUTH_TOKEN, SUPABASE_SECRET_KEY env vars.
"""
import os
import subprocess
import logging
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("scheduler")

REPO_DIR = os.getenv("REPO_DIR", "/repo")
OAUTH_TOKEN = os.environ["CLAUDE_CODE_OAUTH_TOKEN"]
SUPABASE_KEY = os.environ["SUPABASE_SECRET_KEY"]

AGENTS = {
    "main":     ("main-agent.md",    "claude-sonnet-4-5",  "Main agent"),
    "reviewer": ("reviewer.md",      "claude-sonnet-4-5",  "Reviewer"),
    "watcher":  ("watcher.md",       "claude-haiku-4-5",   "Control Room watcher"),
    "scout":    ("viral-scout.md",   "claude-sonnet-4-5",  "Viral Scout"),
    "planner":  ("weekly-planner.md","claude-sonnet-4-5",  "Weekly planner"),
    "tracker":  ("post-tracker.md",  "claude-haiku-4-5",   "Post tracker"),
}

PROMPT_TMPL = (
    "You are the GoMax {name} (agent id: {id}), running on a schedule.\n"
    "Read agents/BRIEF.md and agents/_common.md first, then agents/{file}, and do that job exactly.\n"
    "Save tokens: open long docs only for the part your task needs, never whole.\n"
    "Never post or publish anything, never spend generation credits, never write approvals.\n"
    "Today (IST): run `TZ=Asia/Kolkata date`."
)


def has_waiting(agent_id: str) -> bool:
    """Return True if there is work waiting for this agent (skips Claude call if not)."""
    try:
        result = subprocess.run(
            ["python3", "scripts/cr.py", "waiting", "--agent", agent_id],
            cwd=REPO_DIR,
            capture_output=True,
            text=True,
            timeout=30,
            env={**os.environ, "SUPABASE_SECRET_KEY": SUPABASE_KEY},
        )
        last = (result.stdout.strip().splitlines() or ["0"])[-1]
        return int(last) > 0
    except Exception as e:
        log.warning("waiting check failed for %s: %s — running anyway", agent_id, e)
        return True


def run_agent(agent_id: str, check_waiting: bool = True):
    if agent_id not in AGENTS:
        log.error("unknown agent: %s", agent_id)
        return

    file, model, name = AGENTS[agent_id]

    if check_waiting and agent_id not in ("scout", "planner"):
        if not has_waiting(agent_id):
            log.info("[%s] nothing waiting — skipping", agent_id)
            return

    prompt = PROMPT_TMPL.format(id=agent_id, name=name, file=file)
    log.info("[%s] starting — model=%s", agent_id, model)

    cmd = [
        "claude",
        "--model", model,
        "--max-turns", "60",
        "--allowedTools", "Bash,Read,Write,Edit,Glob,Grep,WebSearch,WebFetch",
        "--prompt", prompt,
    ]

    try:
        proc = subprocess.run(
            cmd,
            cwd=REPO_DIR,
            timeout=2700,  # 45 min — same as agents.yml timeout-minutes
            env={
                **os.environ,
                "CLAUDE_CODE_OAUTH_TOKEN": OAUTH_TOKEN,
                "SUPABASE_SECRET_KEY": SUPABASE_KEY,
            },
        )
        log.info("[%s] finished — exit=%d", agent_id, proc.returncode)
    except subprocess.TimeoutExpired:
        log.error("[%s] timed out after 45 min", agent_id)
    except Exception as e:
        log.error("[%s] failed: %s", agent_id, e)


def main():
    sched = BlockingScheduler(timezone="UTC")

    # Cron schedules mirror agents.yml exactly (all UTC)
    sched.add_job(lambda: run_agent("main"),    CronTrigger.from_crontab("11 3 * * *"),    id="main")
    sched.add_job(lambda: run_agent("reviewer"),CronTrigger.from_crontab("11 4 * * *"),    id="reviewer")
    sched.add_job(lambda: run_agent("watcher"), CronTrigger.from_crontab("37 3-17 * * *"), id="watcher-quick")
    sched.add_job(lambda: run_agent("watcher"), CronTrigger.from_crontab("41 6,10,14 * * *"), id="watcher-full")
    sched.add_job(lambda: run_agent("scout"),   CronTrigger.from_crontab("53 5 * * 1,3,5"), id="scout")
    sched.add_job(lambda: run_agent("planner"), CronTrigger.from_crontab("17 13 * * 0"),   id="planner")

    log.info("GoMax scheduler started — 6 agent schedules active")
    sched.start()


if __name__ == "__main__":
    main()
