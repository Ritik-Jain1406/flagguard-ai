# 🚩 FlagGuard AI

**AI-Powered Release Safety Agent | Human-in-the-Loop | Feature Flags**

FlagGuard AI is an automated release-safety tool that analyzes Git changes, detects production risks, and protects sensitive code using feature flags.

It helps prevent risky changes to pricing, discounts, payments, and authentication logic from reaching production without proper review.

## ✨ Key Features

- **AI Risk Detection** – Analyzes unstaged `git diff` changes using Gemini API with a deterministic local fallback.
- **Human Approval** – Displays a risk report and code preview before applying any changes.
- **Automatic Feature Flags** – Creates Flagsmith feature flags in a safe `OFF` state.
- **Safe Code Wrapping** – Protects experimental logic while preserving stable code as the default fallback.
- **Instant Kill-Switch** – Enable or disable risky features directly from Flagsmith Cloud without redeployment.

## 🛠️ Tech Stack

`Python` · `Gemini API` · `Flagsmith` · `Git` · `Rich`

## 📁 Project Structure

```text
flagguard-ai/
├── flagguard.py          # Release safety CLI agent
├── checkout_service.py   # Feature-flagged checkout demo
├── .gitignore            # Environment and cache exclusions
└── README.md             # Project documentation
```

## ⚙️ Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Ritik-Jain1406/flagguard-ai.git
cd flagguard-ai
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install flagsmith google-genai requests python-dotenv rich
```

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
FLAGSMITH_ORG_API_KEY=your_flagsmith_organization_api_key
FLAGSMITH_PROJECT_ID=your_flagsmith_project_id
FLAGSMITH_SERVER_KEY=your_flagsmith_environment_server_key
```

## 🚀 Usage

### Step 1: Introduce a Risky Change

Modify sensitive logic in `checkout_service.py` without staging the changes.

### Step 2: Run FlagGuard AI

```bash
python flagguard.py
```

### Step 3: Review and Approve

Review the risk report and guarded-code preview.

Type `y` to approve feature-flag creation and code wrapping, or `n` to cancel.

### Step 4: Verify Safe Default

With the feature flag **OFF**, run:

```bash
python checkout_service.py
```

Expected output:

```python
{
    'user_id': 'user_101',
    'status': 'success',
    'engine': 'v1_stable',
    'total_charged': 1180.0
}
```

### Step 5: Test the Kill-Switch

1. Enable `experimental_checkout_pricing` in Flagsmith Cloud.
2. Run `python checkout_service.py` again.
3. The experimental pricing engine becomes active.
4. Disable the flag to instantly return to the stable implementation.

## 🔐 Safety First

- Experimental features are disabled by default.
- Human approval is required before modifying code.
- Stable logic remains the fallback.
- Feature rollout can be controlled remotely through Flagsmith.

## 🎯 Project Goal

To demonstrate how **AI-assisted code review, feature flags, and human approval** can work together to make software releases safer and more reliable.

---

*Built to make risky releases safer, one feature flag at a time.*
