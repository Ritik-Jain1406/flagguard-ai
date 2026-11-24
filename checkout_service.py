import os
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
        return {
            "user_id": user_id,
            "status": "success",
            "engine": "v2_experimental_pricing",
            "total_charged": total,
        }

    # Safe fallback baseline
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
