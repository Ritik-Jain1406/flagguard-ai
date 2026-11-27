\# FlagGuard AI



AI-powered release safety agent that inspects `git diff` changes for production risk, requests human-in-the-loop approval, auto-provisions Flagsmith feature flags, and wraps risky logic safely.



\## What It Does



Shipping unguarded changes to sensitive paths (pricing, discounts, payments, authentication) can cause immediate production incidents and revenue loss. FlagGuard AI acts as an automated release guardrail before code goes live:



1\. \*\*Risk Detection:\*\* Inspects unstaged changes via `git diff` using the Gemini API (`google-genai`)—with a fast, deterministic local fallback so pipelines never stall.

2\. \*\*Human-in-the-Loop Approval:\*\* Displays a terminal risk report and syntax-highlighted preview of the guarded file, pausing at an explicit `\[y/n]` confirmation prompt before making any changes.

3\. \*\*Auto-Flag Provisioning:\*\* Calls the Flagsmith REST Management API to automatically create a new feature flag in safe `OFF` mode (`default\_enabled: False`).

4\. \*\*Safe Code Wrapping:\*\* Wraps the risky code path behind the Flagsmith Python SDK (`flagsmith.get\_environment\_flags().is\_feature\_enabled(...)`), keeping the original stable logic as the default fallback.

5\. \*\*Instant Kill-Switch:\*\* Toggle the feature `ON` or `OFF` live in Flagsmith Cloud without modifying or redeploying code.



\## Project Structure



&#x20;   flagguard-ai/

&#x20;   ├── flagguard.py          # CLI release-safety agent (diff analysis, Flagsmith API, code wrapper)

&#x20;   ├── checkout\_service.py   # Sample checkout service protected by Flagsmith feature flags

&#x20;   ├── .gitignore            # Excludes .env, venv/, and \_\_pycache\_\_/

&#x20;   └── README.md             # Setup and usage instructions



\## Setup \& Installation



\### 1. Clone the repository \& create a virtual environment



&#x20;   git clone https://github.com/Ritik-Jain1406/flagguard-ai.git

&#x20;   cd flagguard-ai

&#x20;   python -m venv venv

&#x20;   venv\\Scripts\\activate



\### 2. Install dependencies



&#x20;   pip install flagsmith google-genai requests python-dotenv rich



\### 3. Configure environment variables



Create a `.env` file in the project root with your API keys:



&#x20;   GEMINI\_API\_KEY=your\_gemini\_api\_key

&#x20;   FLAGSMITH\_ORG\_API\_KEY=your\_flagsmith\_organization\_api\_key

&#x20;   FLAGSMITH\_PROJECT\_ID=your\_flagsmith\_project\_id

&#x20;   FLAGSMITH\_SERVER\_KEY=your\_flagsmith\_environment\_server\_key



\## How to Run \& Test



1\. \*\*Introduce a risky change\*\* in `checkout\_service.py` (for example, modifying pricing or discount logic) without staging it.

2\. \*\*Run FlagGuard AI:\*\*



&#x20;      python flagguard.py



3\. \*\*Approve flag creation:\*\* Review the risk panel and wrapped code preview, then type `y` to create the flag in Flagsmith (`OFF` by default) and update `checkout\_service.py`.

4\. \*\*Verify safe default (`Flag OFF`):\*\*



&#x20;      python checkout\_service.py

&#x20;      # Output: {'user\_id': 'user\_101', 'status': 'success', 'engine': 'v1\_stable', 'total\_charged': 1180.0}



5\. \*\*Test live rollout \& kill-switch (`Flag ON` -> `Flag OFF`):\*\*

&#x20;  - Toggle `experimental\_checkout\_pricing` \*\*ON\*\* in your Flagsmith Cloud dashboard and run `python checkout\_service.py` again—it switches live to `v2\_experimental\_pricing` (`590.0`).

&#x20;  - Toggle it back \*\*OFF\*\* to instantly revert to `v1\_stable` (`1180.0`) with zero code changes.

