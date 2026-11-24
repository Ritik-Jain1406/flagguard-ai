import os
from dotenv import load_dotenv
from flagsmith import Flagsmith

load_dotenv()

flagsmith = Flagsmith(environment_key=os.getenv("FLAGSMITH_SERVER_KEY"))


def process_checkout(user_id: str, amount: float) -> dict:
    # Standard stable checkout flow
    tax = round(amount * 0.18, 2)
    total = round(amount + tax, 2)
    return {
        "user_id": user_id,
        "status": "success",
        "engine": "v1_stable",
        "total_charged": total,
    }


if __name__ == "__main__":
    print(process_checkout("user_101", 1000.0))