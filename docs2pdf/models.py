"""Data models for accessibility suggestions and reports."""

from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
from enum import Enum


class SuggestionType(Enum):
    """Types of accessibility suggestions."""
    HEADING = "heading"
    TABLE = "table"
    ALT_TEXT = "alt_text"
    READING_ORDER = "reading_order"
    STRUCTURE = "structure"
    LIST = "list"


class IssueSeverity(Enum):
    """Severity levels for accessibility issues."""
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


@dataclass
class AccessibilitySuggestion:
    """Base class for accessibility suggestions."""
    suggestion_type: SuggestionType = SuggestionType.STRUCTURE
    element_id: str = ""
    description: str = ""
    confidence: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class HeadingSuggestion(AccessibilitySuggestion):
    """Suggestion for heading detection and classification."""
    text: str = ""
    level: int = 1  # 1-6 for H1-H6
    position: Dict[str, float] = field(default_factory=dict)  # x, y coordinates
    
    def __post_init__(self):
        self.suggestion_type = SuggestionType.HEADING


@dataclass
class TableSuggestion(AccessibilitySuggestion):
    """Suggestion for table boundary detection and structure."""
    boundaries: Dict[str, float] = field(default_factory=dict)  # x, y, width, height
    rows: int = 0
    columns: int = 0
    has_header: bool = False
    
    def __post_init__(self):
        self.suggestion_type = SuggestionType.TABLE


@dataclass
class AltTextSuggestion(AccessibilitySuggestion):
    """Suggestion for alternative text for images."""
    image_id: str = ""
    current_alt_text: Optional[str] = None
    suggested_alt_text: str = ""
    
    def __post_init__(self):
        self.suggestion_type = SuggestionType.ALT_TEXT


@dataclass
class ReadingOrderSuggestion(AccessibilitySuggestion):
    """Suggestion for reading order changes."""
    current_order: List[str] = field(default_factory=list)
    suggested_order: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        self.suggestion_type = SuggestionType.READING_ORDER


@dataclass
class ListSuggestion(AccessibilitySuggestion):
    """Suggestion for list detection and tagging."""
    items: List[str] = field(default_factory=list)
    list_type: str = "unordered"  # "ordered" or "unordered"
    position: Dict[str, float] = field(default_factory=dict)
    
    def __post_init__(self):
        self.suggestion_type = SuggestionType.LIST


@dataclass
class AccessibilityIssue:
    """An accessibility issue found by PAC or AI."""
    issue_type: str
    severity: IssueSeverity
    description: str
    element_id: Optional[str] = None
    page_number: Optional[int] = None
    explanation: Optional[str] = None
    remediation: Optional[str] = None


@dataclass
class PACReport:
    """Report from PAC (PDF Accessibility Checker) test."""
    pdf_path: str
    passed: bool
    errors: List[AccessibilityIssue] = field(default_factory=list)
    warnings: List[AccessibilityIssue] = field(default_factory=list)
    info: List[AccessibilityIssue] = field(default_factory=list)
    score: Optional[float] = None
    raw_output: Optional[str] = None

