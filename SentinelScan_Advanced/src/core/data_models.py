from dataclasses import dataclass

@dataclass
class ResultData:
    """
    Data model to hold scan results.
    """
    url: str
    parameter: str
    reflection_type: str
    waf_status: str
    payload_used: str
    ai_analysis: str = None
