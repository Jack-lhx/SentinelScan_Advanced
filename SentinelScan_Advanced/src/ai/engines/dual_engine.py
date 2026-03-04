import time
import random
from PyQt6.QtCore import QThread, pyqtSignal

class AIStreamWorker(QThread):
    """
    Worker thread that streams text token by token to simulate a typewriter effect.
    """
    stream_signal = pyqtSignal(str, bool)  # (chunk, is_finished)

    def __init__(self, full_text):
        super().__init__()
        self.full_text = full_text

    def run(self):
        # Simulate network latency before start
        time.sleep(random.uniform(0.5, 1.0))
        
        chunk_size = 3
        for i in range(0, len(self.full_text), chunk_size):
            chunk = self.full_text[i:i+chunk_size]
            self.stream_signal.emit(chunk, False)
            # Random delay for "typing" feel
            time.sleep(random.uniform(0.01, 0.05))
        
        self.stream_signal.emit("", True)

class POCVerifier(QThread):
    """
    Worker to verify a specific POC payload.
    """
    result_signal = pyqtSignal(str, bool) # (status_msg, success)

    def __init__(self, url, payload):
        super().__init__()
        self.url = url
        self.payload = payload

    def run(self):
        time.sleep(random.uniform(1.0, 2.5)) # Simulate HTTP request
        
        # Mock verification logic
        success = random.choice([True, False])
        if success:
            msg = f"[SUCCESS] 200 OK - Payload Reflected (Length: {random.randint(500, 2000)})"
        else:
            msg = f"[FAILED] 403 Forbidden - WAF Blocked"
            
        self.result_signal.emit(msg, success)

class DualAIEngine:
    """
    Dual-mode AI Engine: Mitigation Expert & Offensive Matrix.
    """
    
    def generate_mitigation_analysis(self, result_data):
        """
        Generates analysis for the Defense Window.
        """
        return (
            f"--- 🛡️ MITIGATION EXPERT REPORT ---\n\n"
            f"Context: {result_data.parameter} in {result_data.url}\n"
            f"Reflection: {result_data.reflection_type}\n\n"
            f"### Vulnerable Code Analysis\n"
            f"The application likely echoes the '{result_data.parameter}' parameter directly into the HTML without sanitization.\n"
            f"```python\n"
            f"# Vulnerable Line (Estimated)\n"
            f"return f\"<div>Search results for: {{request.args.get('{result_data.parameter}')}}</div>\"\n"
            f"```\n\n"
            f"### Recommended Fix (Diff)\n"
            f"```diff\n"
            f"- return f\"<div>Search results for: {{request.args.get('{result_data.parameter}')}}</div>\"\n"
            f"+ from markupsafe import escape\n"
            f"+ return f\"<div>Search results for: {{escape(request.args.get('{result_data.parameter}'))}}</div>\"\n"
            f"```\n\n"
            f"### Principle\n"
            f"Using HTML Entity Encoding (e.g., converting < to &lt;) neutralizes the browser's ability to interpret the data as executable code."
        )

    def generate_offensive_pocs(self, result_data):
        """
        Generates POCs for the Attack Window.
        Returns a list of dicts: {'name': str, 'payload': str}
        """
        base_payload = result_data.payload_used
        
        # Generate some mock variations
        pocs = [
            {
                "name": "Standard Injection", 
                "payload": base_payload
            },
            {
                "name": "HTML5 Autofocus Bypass", 
                "payload": "\" onfocus=\"alert(1)\" autofocus=\""
            },
            {
                "name": "SVG Context", 
                "payload": "<svg/onload=alert(1)>"
            },
            {
                "name": "Polyglot Mix", 
                "payload": "javascript://%250Aalert(1)//"
            }
        ]
        return pocs

    def chat_response(self, mode, user_query, context_data):
        """
        Simulates a chat response based on mode.
        """
        if mode == "defense":
            return f"Thinking about defense strategies for '{user_query}'...\n\nStrict Contextual Escaping is preferred over filtering because filters (blacklists) are easily bypassed by obfuscation, whereas escaping renders the data inert regardless of content."
        else:
            return f"Analyzing bypass vectors for '{user_query}'...\n\nTry using double URL encoding or mixed-case event handlers (e.g., oNMoUsEoVeR) to evade simple regex-based WAF rules."
