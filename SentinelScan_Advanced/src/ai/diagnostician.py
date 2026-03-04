import time

class AIDiagnostician:
    """
    Simulates an AI service for analyzing vulnerabilities.
    """
    
    def __init__(self):
        self.prompt_template = (
            "You are a security expert. Analyze the following vulnerability context:\n"
            "URL: {url}\n"
            "Parameter: {parameter}\n"
            "Payload: {payload}\n"
            "Reflection Type: {reflection_type}\n"
            "WAF Status: {waf_status}\n\n"
            "Provide a brief risk assessment and mitigation advice."
        )

    def analyze_vulnerability(self, result_data) -> str:
        """
        Mocks an OpenAI API call to analyze the vulnerability.
        """
        context = {
            "url": result_data.url,
            "parameter": result_data.parameter,
            "payload": result_data.payload_used,
            "reflection_type": result_data.reflection_type,
            "waf_status": result_data.waf_status
        }
        
        prompt = self.prompt_template.format(**context)
        
        # Simulate network latency for API call
        time.sleep(1.5)
        
        # Mock response based on input
        response = (
            f"--- AI Security Analysis ---\n"
            f"Target: {result_data.url}\n\n"
            f"Risk Assessment:\n"
            f"The parameter '{result_data.parameter}' appears to be vulnerable to Cross-Site Scripting (XSS). "
            f"The payload was reflected with type '{result_data.reflection_type}'.\n\n"
            f"WAF Status: {result_data.waf_status}\n\n"
            f"Mitigation:\n"
            f"1. Implement strict input validation on '{result_data.parameter}'.\n"
            f"2. Apply context-aware output encoding.\n"
            f"3. Consider using Content Security Policy (CSP)."
        )
        
        return response
