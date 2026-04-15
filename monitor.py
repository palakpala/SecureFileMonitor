from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import time
from logger import log_event
from hash_checker import get_file_hash

file_hashes = {}

event_counter = 0
start_time = time.time()

class MonitorHandler(FileSystemEventHandler):

    def ignore_file(self, path):
        # Ignore hidden/system files and logs
        if "/." in path:
            return True
        if "logs.txt" in path:
            return True
        return False

    def detect_bulk_activity(self, path):
        global event_counter, start_time

        event_counter += 1

        # Improved bulk detection (more flexible)
        if time.time() - start_time < 10:
            if event_counter >= 3:
                log_event("🚨 BULK ACTIVITY", path)
        else:
            event_counter = 0
            start_time = time.time()

    def on_created(self, event):
        if not event.is_directory and not self.ignore_file(event.src_path):
            time.sleep(0.3)

            file_hashes[event.src_path] = get_file_hash(event.src_path)

            self.detect_bulk_activity(event.src_path)
            log_event("📁 FILE CREATED", event.src_path)

    def on_modified(self, event):
        if not event.is_directory and not self.ignore_file(event.src_path):
            time.sleep(0.3)

            new_hash = get_file_hash(event.src_path)
            old_hash = file_hashes.get(event.src_path)

            if old_hash is not None and new_hash != old_hash:
                log_event("🔐 INTEGRITY ALERT", event.src_path)

            file_hashes[event.src_path] = new_hash

            self.detect_bulk_activity(event.src_path)
            log_event("✏️ FILE MODIFIED", event.src_path)

    def on_deleted(self, event):
        if not event.is_directory and not self.ignore_file(event.src_path):
            file_hashes.pop(event.src_path, None)

            self.detect_bulk_activity(event.src_path)
            log_event("🗑️ FILE DELETED", event.src_path)

    def on_moved(self, event):
        if not event.is_directory and not self.ignore_file(event.src_path):
            file_hashes[event.dest_path] = file_hashes.pop(event.src_path, None)

            self.detect_bulk_activity(event.dest_path)
            log_event("🔄 FILE MOVED", f"{event.src_path} → {event.dest_path}")


def start_monitor(path):
    observer = Observer()
    handler = MonitorHandler()
    observer.schedule(handler, path, recursive=True)
    observer.start()

    print(f"🚀 Monitoring started on: {path}")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Stopping monitoring...")
        observer.stop()

        from report import generate_report
        generate_report()

    observer.join()