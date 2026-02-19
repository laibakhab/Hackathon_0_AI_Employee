import shutil
import time
from pathlib import Path

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

INBOX_PATH = Path("AI_Employee_Vault/Inbox")
NEEDS_ACTION_PATH = Path("AI_Employee_Vault/Needs_Action")


class InboxHandler(FileSystemEventHandler):
    def on_created(self, event):
        if event.is_directory:
            return

        source = Path(event.src_path)
        destination = NEEDS_ACTION_PATH / source.name

        shutil.copy2(source, destination)
        print(f"[AI Employee] New file detected: '{source.name}'")
        print(f"              Copied to: Needs_Action/{source.name}")
        print(f"              Original preserved in: Inbox/{source.name}")
        print("-" * 50)


def main():
    INBOX_PATH.mkdir(parents=True, exist_ok=True)
    NEEDS_ACTION_PATH.mkdir(parents=True, exist_ok=True)

    event_handler = InboxHandler()
    observer = Observer()
    observer.schedule(event_handler, path=str(INBOX_PATH), recursive=False)
    observer.start()

    print("[AI Employee] Filesystem Watcher Started")
    print(f"              Monitoring: {INBOX_PATH}")
    print(f"              Copying to: {NEEDS_ACTION_PATH}")
    print("              Press Ctrl+C to stop.")
    print("-" * 50)

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        print("\n[AI Employee] Watcher stopped.")

    observer.join()


if __name__ == "__main__":
    main()
