"""Interactive review system for AI-generated accessibility suggestions."""

from typing import List, Dict, Optional, Callable
from dataclasses import dataclass

from docs2pdf.models import (
    AccessibilitySuggestion,
    HeadingSuggestion,
    TableSuggestion,
    AltTextSuggestion,
    ReadingOrderSuggestion,
    SuggestionType,
)


@dataclass
class ReviewDecision:
    """A decision made during interactive review."""
    suggestion: AccessibilitySuggestion
    accepted: bool
    modified: Optional[AccessibilitySuggestion] = None


class InteractiveReviewer:
    """Interactive system for reviewing accessibility suggestions."""
    
    def __init__(self, interactive: bool = True):
        """
        Initialize interactive reviewer.
        
        Args:
            interactive: If True, prompts user for input. If False, uses programmatic interface.
        """
        self.interactive = interactive
        self.decisions: List[ReviewDecision] = []
    
    def review_suggestions(
        self,
        suggestions: List[AccessibilitySuggestion],
        auto_accept_confidence_threshold: float = 0.9
    ) -> List[AccessibilitySuggestion]:
        """
        Review suggestions interactively or programmatically.
        
        Args:
            suggestions: List of suggestions to review
            auto_accept_confidence_threshold: Auto-accept suggestions above this confidence (when non-interactive)
        
        Returns:
            List of accepted suggestions (potentially modified)
        """
        if not self.interactive:
            # Non-interactive mode: auto-accept suggestions above threshold
            # If threshold is too high and no suggestions meet it, lower it progressively
            accepted = [
                s for s in suggestions
                if s.confidence >= auto_accept_confidence_threshold
            ]
            
            # If no suggestions meet the threshold, try accepting all with confidence > 0.5
            if not accepted and suggestions:
                accepted = [
                    s for s in suggestions
                    if s.confidence >= 0.5
                ]
            
            # If still none, accept all suggestions (user can review later)
            if not accepted and suggestions:
                accepted = suggestions
            
            self.decisions = [
                ReviewDecision(suggestion=s, accepted=True)
                for s in accepted
            ]
            return accepted
        
        # Interactive mode: prompt user for each suggestion
        accepted_suggestions = []
        
        # Group suggestions by type for better UX
        by_type = self._group_by_type(suggestions)
        
        for suggestion_type, type_suggestions in by_type.items():
            print(f"\n{'='*60}")
            print(f"Reviewing {suggestion_type.value} suggestions: {len(type_suggestions)} found")
            print(f"{'='*60}\n")
            
            for i, suggestion in enumerate(type_suggestions, 1):
                decision = self._review_single_suggestion(suggestion, i, len(type_suggestions))
                self.decisions.append(decision)
                
                if decision.accepted:
                    accepted_suggestions.append(
                        decision.modified if decision.modified else decision.suggestion
                    )
        
        return accepted_suggestions
    
    def _group_by_type(self, suggestions: List[AccessibilitySuggestion]) -> Dict[SuggestionType, List[AccessibilitySuggestion]]:
        """Group suggestions by type."""
        grouped = {}
        for suggestion in suggestions:
            suggestion_type = suggestion.suggestion_type
            if suggestion_type not in grouped:
                grouped[suggestion_type] = []
            grouped[suggestion_type].append(suggestion)
        return grouped
    
    def _review_single_suggestion(
        self,
        suggestion: AccessibilitySuggestion,
        index: int,
        total: int
    ) -> ReviewDecision:
        """Review a single suggestion interactively."""
        print(f"\n[{index}/{total}] {suggestion.suggestion_type.value.upper()}")
        print(f"Description: {suggestion.description}")
        print(f"Confidence: {suggestion.confidence:.2%}")
        
        # Type-specific display
        if isinstance(suggestion, HeadingSuggestion):
            print(f"Heading: {suggestion.text}")
            print(f"Level: H{suggestion.level}")
        elif isinstance(suggestion, TableSuggestion):
            print(f"Table: {suggestion.rows} rows × {suggestion.columns} columns")
            if suggestion.has_header:
                print("Has header row")
        elif isinstance(suggestion, AltTextSuggestion):
            print(f"Image ID: {suggestion.image_id}")
            if suggestion.current_alt_text:
                print(f"Current alt-text: {suggestion.current_alt_text}")
            print(f"Suggested alt-text: {suggestion.suggested_alt_text}")
        elif isinstance(suggestion, ReadingOrderSuggestion):
            print(f"Current order: {len(suggestion.current_order)} elements")
            print(f"Suggested order: {len(suggestion.suggested_order)} elements")
        
        # Get user decision
        while True:
            choice = input("\nAccept? (y/n/e=edit/q=quit/s=skip all): ").strip().lower()
            
            if choice == 'q':
                print("Review cancelled.")
                return ReviewDecision(suggestion=suggestion, accepted=False)
            elif choice == 's':
                print("Skipping remaining suggestions.")
                return ReviewDecision(suggestion=suggestion, accepted=False)
            elif choice == 'y':
                return ReviewDecision(suggestion=suggestion, accepted=True)
            elif choice == 'n':
                return ReviewDecision(suggestion=suggestion, accepted=False)
            elif choice == 'e':
                modified = self._edit_suggestion(suggestion)
                if modified:
                    return ReviewDecision(
                        suggestion=suggestion,
                        accepted=True,
                        modified=modified
                    )
            else:
                print("Invalid choice. Please enter y, n, e, q, or s.")
    
    def _edit_suggestion(self, suggestion: AccessibilitySuggestion) -> Optional[AccessibilitySuggestion]:
        """Edit a suggestion interactively."""
        if isinstance(suggestion, HeadingSuggestion):
            print("\nEditing heading suggestion:")
            new_text = input(f"Text [{suggestion.text}]: ").strip()
            if not new_text:
                new_text = suggestion.text
            
            level_input = input(f"Level (1-6) [{suggestion.level}]: ").strip()
            new_level = int(level_input) if level_input.isdigit() else suggestion.level
            new_level = max(1, min(6, new_level))
            
            return HeadingSuggestion(
                element_id=suggestion.element_id,
                text=new_text,
                level=new_level,
                position=suggestion.position,
                description=suggestion.description,
                confidence=suggestion.confidence,
                metadata=suggestion.metadata
            )
        
        elif isinstance(suggestion, AltTextSuggestion):
            print("\nEditing alt-text suggestion:")
            new_alt_text = input(f"Alt-text [{suggestion.suggested_alt_text}]: ").strip()
            if not new_alt_text:
                return None  # User cancelled
            
            return AltTextSuggestion(
                element_id=suggestion.element_id,
                image_id=suggestion.image_id,
                current_alt_text=suggestion.current_alt_text,
                suggested_alt_text=new_alt_text,
                description=suggestion.description,
                confidence=suggestion.confidence,
                metadata=suggestion.metadata
            )
        
        elif isinstance(suggestion, ReadingOrderSuggestion):
            print("\nReading order editing not yet implemented in interactive mode.")
            print("Current order:", suggestion.current_order)
            print("Suggested order:", suggestion.suggested_order)
            return None
        
        else:
            print("Editing not supported for this suggestion type.")
            return None
    
    def get_summary(self) -> Dict:
        """Get a summary of review decisions."""
        total = len(self.decisions)
        accepted = sum(1 for d in self.decisions if d.accepted)
        rejected = total - accepted
        modified = sum(1 for d in self.decisions if d.modified is not None)
        
        return {
            "total": total,
            "accepted": accepted,
            "rejected": rejected,
            "modified": modified,
            "acceptance_rate": accepted / total if total > 0 else 0.0
        }


class ProgrammaticReviewer(InteractiveReviewer):
    """Programmatic reviewer that accepts/rejects suggestions based on callbacks."""
    
    def __init__(self, decision_callback: Optional[Callable[[AccessibilitySuggestion], ReviewDecision]] = None):
        """
        Initialize programmatic reviewer.
        
        Args:
            decision_callback: Function that takes a suggestion and returns a ReviewDecision
        """
        super().__init__(interactive=False)
        self.decision_callback = decision_callback
    
    def review_suggestions(
        self,
        suggestions: List[AccessibilitySuggestion],
        auto_accept_confidence_threshold: float = 0.9
    ) -> List[AccessibilitySuggestion]:
        """Review suggestions using callback or auto-accept logic."""
        accepted = []
        
        for suggestion in suggestions:
            if self.decision_callback:
                decision = self.decision_callback(suggestion)
            else:
                # Default: auto-accept high-confidence suggestions
                decision = ReviewDecision(
                    suggestion=suggestion,
                    accepted=suggestion.confidence >= auto_accept_confidence_threshold
                )
            
            self.decisions.append(decision)
            
            if decision.accepted:
                accepted.append(
                    decision.modified if decision.modified else decision.suggestion
                )
        
        return accepted


def review_suggestions(
    suggestions: List[AccessibilitySuggestion],
    interactive: bool = True,
    auto_accept_confidence_threshold: float = 0.9
) -> List[AccessibilitySuggestion]:
    """
    Review accessibility suggestions.
    
    Args:
        suggestions: List of suggestions to review
        interactive: If True, prompts user interactively. If False, auto-accepts high-confidence suggestions.
        auto_accept_confidence_threshold: Confidence threshold for auto-acceptance (when non-interactive)
    
    Returns:
        List of accepted suggestions
    """
    reviewer = InteractiveReviewer(interactive=interactive)
    return reviewer.review_suggestions(suggestions, auto_accept_confidence_threshold)

