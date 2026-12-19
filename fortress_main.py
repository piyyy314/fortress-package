import time

from alerts import send_alert


def main(heartbeat_interval=5):
    """Run the Fortress command loop until interrupted."""
    send_alert("Fortress Command started.")
    try:
        while True:
            send_alert("Fortress heartbeat...")
            time.sleep(heartbeat_interval)
    except KeyboardInterrupt:
        send_alert("Fortress Command stopped by user.")


if __name__ == "__main__":
    main()