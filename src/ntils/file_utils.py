import os
import queue
import zlib

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer


class GeneratorFileChangeHandler(FileSystemEventHandler):
    def __init__(self, file_path, change_queue):
        self.file_path = file_path
        self.change_queue = change_queue

    def on_modified(self, event):
        if event.src_path == self.file_path:
            modification_time = os.path.getmtime(self.file_path)
            self.change_queue.put(modification_time)

def watch_file_changes(file_path):
    print(f"Watching for changes in: {file_path}")
    """
    Generator that yields the file path whenever the specified file is modified.
    """
    change_queue = queue.Queue()
    event_handler = GeneratorFileChangeHandler(file_path, change_queue)
    observer = Observer()
    observer.schedule(event_handler, path=os.path.normpath(os.path.dirname(file_path)), recursive=False)
    observer.start()

    prev_value = 0
    try:
        while True:
            value = change_queue.get()
            if value == prev_value:
                continue

            if not change_queue.empty():
                continue

            prev_value = value
            yield value

    finally:
        observer.stop()
        observer.join()

def compute_folder_crc32(folder_path: str) -> int:
    """
    Compute a CRC32 checksum for all files in a folder (recursively),
    including file paths and contents, in a consistent order.

    Args:
        folder_path (str): Path to the folder.

    Returns:
        int: CRC32 checksum of the folder contents.
    """
    crc = 0
    file_list = []
    for root, _, files in os.walk(folder_path):
        for file in files:
            full_path = os.path.join(root, file)
            rel_path = os.path.relpath(full_path, folder_path)
            file_list.append(rel_path)
    file_list.sort()  # Ensure consistent order
    for rel_path in file_list:
        full_path = os.path.join(folder_path, rel_path)
        # Update CRC with file path (as bytes)
        crc = zlib.crc32(rel_path.encode('utf-8'), crc)
        # Update CRC with file content
        with open(full_path, 'rb') as f:
            while True:
                chunk = f.read(65536)
                if not chunk:
                    break
                crc = zlib.crc32(chunk, crc)
    return crc


def compare_crc32(folder_path: str, crc32_file_path: str) -> bool:
    """
    Compares the current CRC32 of a folder with a previously stored CRC32 value in a file.
    Returns True if they match, False otherwise.
    If the CRC32 file does not exist or is invalid, returns False.
    Args:
        folder_path (str): Path to the folder to compute the CRC32.
        crc32_file_path (str): Path to the file containing the previous CRC32 value.
    Returns:
        bool: True if the CRC32 values match, False otherwise.
    """
    try:
        with open(crc32_file_path, "r", encoding="utf-8") as f:
            previous_crc32 = int(f.read().strip(), 16)
    except (FileNotFoundError, ValueError):
        return False

    current_crc32 = compute_folder_crc32(folder_path)

    return previous_crc32 == current_crc32