from datetime import datetime
from pathlib import Path


LOG_FILE = Path(__file__).resolve().with_name("fortress.log")


def send_alert(message: object) -> str:
    """Write an alert to the console and fortress.log.

    The return value is useful to callers and makes the exact formatted
    message deterministic for logging and tests.
    """
    text = str(message)
    line = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {text}"
    print(line)

    log_path = Path(LOG_FILE)
    try:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        with log_path.open("a", encoding="utf-8") as log_file:
            log_file.write(line + "\n")
    except OSError as error:
        print(f"Unable to write alert log: {error}")

    return line