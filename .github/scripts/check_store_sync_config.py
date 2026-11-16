"""Skip unconfigured scheduled Store syncs, but reject invalid manual requests."""
import os
from pathlib import Path


def main():
    enabled = bool(os.environ.get("MSSTORE_PRODUCT_ID", "").strip())
    with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8") as output:
        output.write(f"enabled={str(enabled).lower()}\n")
    if enabled:
        return 0
    message = (
        "Windows Store sync is not configured. Set the MSSTORE_PRODUCT_ID "
        "repository variable only after configuring your own Store product. "
        "Unsigned preview builds do not need this setting."
    )
    with Path(os.environ["GITHUB_STEP_SUMMARY"]).open("a", encoding="utf-8") as summary:
        summary.write(message + "\n")
    if os.environ.get("GITHUB_EVENT_NAME") == "schedule":
        print("::notice::" + message + " Scheduled sync skipped.")
        return 0
    print("::error::" + message)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
