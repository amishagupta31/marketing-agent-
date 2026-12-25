import os
import httpx

OWNER = os.environ.get("GITHUB_OWNER", "Sanidhiaitest")
REPO = os.environ.get("GITHUB_REPO", "gomax_marketing_agent")
WORKFLOW = os.environ.get("GITHUB_WORKFLOW", "agents.yml")
TOKEN = os.environ.get("GITHUB_TOKEN", "")


async def dispatch_workflow(agent: str | None = None, payload: dict | None = None) -> bool:
    headers = {
        "Authorization": f"Bearer {TOKEN}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    body: dict = {"ref": "main"}
    if agent or payload:
        body["inputs"] = {}
        if agent:
            body["inputs"]["agent"] = agent
        if payload:
            body["inputs"].update(payload)

    async with httpx.AsyncClient() as client:
        r = await client.post(
            f"https://api.github.com/repos/{OWNER}/{REPO}/actions/workflows/{WORKFLOW}/dispatches",
            headers=headers,
            json=body,
        )
        return r.status_code == 204
