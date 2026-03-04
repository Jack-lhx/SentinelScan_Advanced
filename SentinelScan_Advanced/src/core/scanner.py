from PyQt6.QtCore import QThread, pyqtSignal
import time
import random
from .data_models import ResultData

class CoreScanner:
    """
    Skeleton of the core scanning logic.
    """
    def scan_target(self, url):
        # Simulate scanning logic
        # In a real tool, this would make HTTP requests, parse HTML, etc.
        time.sleep(0.5) 
        
        # Mock finding a vulnerability
        mock_params = ["id", "search", "q", "token"]
        found_param = random.choice(mock_params)
        
        return ResultData(
            url=url,
            parameter=found_param,
            reflection_type="HTML Context",
            waf_status="Bypassed" if random.random() > 0.5 else "Detected",
            payload_used="<script>alert(1)</script>"
        )

class ScanWorker(QThread):
    """
    Worker thread to run the scan without freezing the GUI.
    """
    log_signal = pyqtSignal(str)
    result_signal = pyqtSignal(object)
    finished_signal = pyqtSignal()

    def __init__(self, target_url):
        super().__init__()
        self.target_url = target_url
        self.scanner = CoreScanner()
        self.is_running = True

    def run(self):
        self.log_signal.emit(f"[*] Starting scan engine for: {self.target_url}")
        
        steps = [
            "Initializing connection...",
            "Analyzing response headers...",
            "Detecting WAF presence...",
            "Fuzzing parameters...",
            "Verifying reflection..."
        ]
        
        for step in steps:
            if not self.is_running:
                break
            time.sleep(0.8)  # Simulate work
            self.log_signal.emit(f"[+] {step}")

        if self.is_running:
            result = self.scanner.scan_target(self.target_url)
            self.log_signal.emit(f"[!] Vulnerability detected on parameter: {result.parameter}")
            self.result_signal.emit(result)

        self.log_signal.emit("[*] Scan finished.")
        self.finished_signal.emit()

    def stop(self):
        self.is_running = False
