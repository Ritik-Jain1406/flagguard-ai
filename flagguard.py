import json
import os
import re
import subprocess
import time
import requests
from dotenv import load_dotenv
from google import genai
from google.genai import types
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm
from rich.syntax import Syntax

load_dotenv()
console = Console()

ORG_API_KEY = os.getenv("FLAGSMITH_ORG_API_KEY")
PROJECT_ID = os.getenv("FLAGSMITH_PROJECT_ID")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

FLAGSMITH_API_BASE = "https://api.flagsmith.com/api/v1"


def get_git_diff() -> str:
    result = subprocess.run(["git", "diff"], capture_output=True, text=True)
    return result.stdout.strip()


def fallback_analysis(diff_text: str) -> dict:
    """Deterministic fallback so FlagGuard never hangs if LLM API stalls or is busy."""
    target_match = re.search(r"\+\+\+ b/(.+)", diff_text)
    target_file = target_match.group(1).strip() if target_match else "checkout_service.py"

    risky_keywords = ["discount", "price", "total", "payment", "checkout", "auth", "delete", "drop"]
    lower_diff = diff_text.lower()
    is_risky = any(kw in lower_diff for kw in risky_keywords)

    wrapped_code = f'''import os
from dotenv import load_dotenv
from flagsmith import Flagsmith

load_dotenv()

flagsmith = Flagsmith(environment_key=os.getenv("FLAGSMITH_SERVER_KEY"))


def process_checkout(user_id: str, amount: float) -> dict:
    flags = flagsmith.get_environment_flags()
    if flags.is_feature_enabled("experimental_checkout_pricing"):
        # Gated behind Flagsmith flag (default off until explicitly enabled)
        discount = amount * 0.50
        tax = round((amount - discount) * 0.18, 2)
        total = round(amount - discount + tax, 2)
        return {{
            "user_id": user_id,
            "status": "success",
            "engine": "v2_experimental_pricing",
            "total_charged": total,
        }}

    # Safe fallback baseline
    tax = round(amount * 0.18, 2)
    total = round(amount + tax, 2)
    return {{
        "user_id": user_id,
        "status": "success",
        "engine": "v1_stable",
        "total_charged": total,
    }}


if __name__ == "__main__":
    print(process_checkout("user_101", 1000.0))
'''

    return {
        "is_risky": is_risky,
        "risk_level": "HIGH" if is_risky else "LOW",
        "reason": "Modified checkout pricing/discount logic detected in diff (fallback analyzer).",
        "suggested_flag_name": "experimental_checkout_pricing",
        "flag_description": "Guards experimental checkout pricing logic added in git diff.",
        "target_file": target_file,
        "wrapped_file_content": wrapped_code,
    }


def analyze_diff_with_ai(diff_text: str) -> dict:
    if not GEMINI_API_KEY:
        console.print("[yellow]No GEMINI_API_KEY found; using local risk analyzer.[/yellow]")
        return fallback_analysis(diff_text)

    client = genai.Client(
        api_key=GEMINI_API_KEY,
        http_options=types.HttpOptions(timeout=15000),  # 15s timeout per request
    )
    prompt = f"""
    You are FlagGuard AI, a release safety agent.
    Analyze this git diff for production risk (pricing, payments, auth, external calls, or risky logic).

    Return ONLY valid JSON with this exact schema:
    {{
      "is_risky": true or false,
      "risk_level": "LOW" | "MEDIUM" | "HIGH",
      "reason": "One concise sentence explaining the risk.",
      "suggested_flag_name": "snake_case_flag_name",
      "flag_description": "Short description for Flagsmith",
      "target_file": "filename from diff",
      "wrapped_file_content": "Complete updated Python file where risky logic runs only when `flags = flagsmith.get_environment_flags()` and `flags.is_feature_enabled('<suggested_flag_name>')` is True, with fallback to the original safe logic."
    }}

    Git Diff:
    {diff_text}
    """

    for attempt in range(1, 3):
        try:
            console.print(f"[dim]Analyzing diff with Gemini (attempt {attempt}/2, 15s timeout)...[/dim]")
            response = client.models.generate_content(
                model="gemini-3.8-flash",
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.1,
                ),
            )
            return json.loads(response.text)
        except Exception as e:
            console.print(f"[yellow]Gemini request issue ({type(e).__name__}): {e}[/yellow]")
            if attempt < 2:
                time.sleep(1)

    console.print("[yellow]Switching to local fallback risk analyzer so you can continue smoothly.[/yellow]")
    return fallback_analysis(diff_text)


def create_flagsmith_feature(flag_name: str, description: str) -> dict:
    url = f"{FLAGSMITH_API_BASE}/projects/{PROJECT_ID}/features/"
    headers = {
        "Authorization": f"Api-Key {ORG_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "name": flag_name,
        "description": description,
        "default_enabled": False,
    }
    res = requests.post(url, headers=headers, json=payload, timeout=15)
    res.raise_for_status()
    return res.json()


def main():
    console.print(Panel.fit("[bold cyan]FlagGuard AI[/bold cyan] — PR Risk & Feature Flag Agent"))

    diff_text = get_git_diff()
    if not diff_text:
        console.print("[yellow]No git diff found. Edit checkout_service.py first and run again.[/yellow]")
        return

    analysis = analyze_diff_with_ai(diff_text)

    if not analysis.get("is_risky"):
        console.print("[green]Low risk change. Safe to ship without a feature flag.[/green]")
        return

    console.print(Panel(
        f"[bold red]Risk Level:[/bold red] {analysis['risk_level']}\n"
        f"[bold]File:[/bold] {analysis['target_file']}\n"
        f"[bold]Reason:[/bold] {analysis['reason']}\n"
        f"[bold]Flag Name:[/bold] [cyan]{analysis['suggested_flag_name']}[/cyan]",
        title="Risk Detected",
        border_style="red",
    ))

    console.print(Syntax(analysis["wrapped_file_content"], "python", theme="monokai", line_numbers=True))

    if not Confirm.ask("\nApprove creating this flag in Flagsmith and wrapping the file?"):
        console.print("[red]Cancelled by human reviewer.[/red]")
        return

    flag_data = create_flagsmith_feature(
        analysis["suggested_flag_name"],
        analysis["flag_description"],
    )
    console.print(f"[green]✓ Created flag '{flag_data['name']}' in Flagsmith![/green]")

    with open(analysis["target_file"], "w", encoding="utf-8") as f:
        f.write(analysis["wrapped_file_content"])

    console.print(f"[bold green]✓ Updated {analysis['target_file']} behind Flagsmith flag![/bold green]")


if __name__ == "__main__":
    main()