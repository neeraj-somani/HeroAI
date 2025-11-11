"""Input/output validation guardrails using Guardrails AI and regex patterns."""
from typing import Optional, Any
import re
import logging

logger = logging.getLogger(__name__)

# Guardrails statistics
_guardrails_stats = {
    "validations": 0,
    "violations": 0,
    "pii_detections": 0,
    "profanity_detections": 0,
    "toxic_detections": 0,
}


class GuardrailsValidationError(Exception):
    """Exception raised when guardrails validation fails."""
    pass


class GuardrailsValidator:
    """Validator for input/output using regex patterns and basic validation."""
    
    def __init__(self):
        """Initialize guardrails validator."""
        # PII detection patterns
        self.pii_patterns = {
            "email": re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'),
            "phone": re.compile(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b|\b\(\d{3}\)\s?\d{3}[-.]?\d{4}\b'),
            "ssn": re.compile(r'\b\d{3}-\d{2}-\d{4}\b|\b\d{9}\b'),
            "credit_card": re.compile(r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b'),
        }
        
        # Basic profanity list (can be expanded)
        self.profanity_words = {
            # Add common profanity words here (keeping minimal for now)
            # In production, use a comprehensive profanity list or API
        }
        
        logger.info("Guardrails validator initialized")
    
    def _detect_pii(self, text: str) -> list[dict[str, str]]:
        """Detect PII in text using regex patterns."""
        detected = []
        for pii_type, pattern in self.pii_patterns.items():
            matches = pattern.findall(text)
            if matches:
                detected.append({
                    "type": pii_type.upper(),
                    "matches": matches[:3],  # Limit to first 3 matches
                })
        return detected
    
    def _detect_profanity(self, text: str) -> bool:
        """Detect profanity in text (basic implementation)."""
        text_lower = text.lower()
        # Check against profanity list
        for word in self.profanity_words:
            if word.lower() in text_lower:
                return True
        return False
    
    def validate_input(self, text: str, validate_pii: bool = True, validate_profanity: bool = True, validate_toxic: bool = False) -> dict[str, Any]:
        """
        Validate input text against guardrails.
        
        Args:
            text: Text to validate
            validate_pii: Whether to check for PII
            validate_profanity: Whether to check for profanity
            validate_toxic: Whether to check for toxic language (not implemented yet)
            
        Returns:
            Dictionary with validation results
            
        Raises:
            GuardrailsValidationError: If validation fails
        """
        _guardrails_stats["validations"] += 1
        
        validation_results = {
            "valid": True,
            "violations": [],
            "pii_detected": False,
            "profanity_detected": False,
            "toxic_detected": False,
        }
        
        try:
            # PII Detection
            if validate_pii:
                pii_detected = self._detect_pii(text)
                if pii_detected:
                    _guardrails_stats["violations"] += 1
                    _guardrails_stats["pii_detections"] += 1
                    validation_results["valid"] = False
                    validation_results["pii_detected"] = True
                    for pii in pii_detected:
                        validation_results["violations"].append({
                            "type": "PII",
                            "message": f"{pii['type']} detected in input",
                            "details": f"Found {len(pii['matches'])} instance(s)",
                        })
                    logger.warning(f"PII detected in input: {pii_detected}")
            
            # Profanity Detection
            if validate_profanity:
                if self._detect_profanity(text):
                    _guardrails_stats["violations"] += 1
                    _guardrails_stats["profanity_detections"] += 1
                    validation_results["valid"] = False
                    validation_results["profanity_detected"] = True
                    validation_results["violations"].append({
                        "type": "PROFANITY",
                        "message": "Profanity detected in input",
                        "details": "Inappropriate language found",
                    })
                    logger.warning("Profanity detected in input")
            
            # Toxic Language Detection (placeholder for future implementation)
            if validate_toxic:
                # TODO: Implement toxic language detection
                pass
            
            # If validation failed, raise exception
            if not validation_results["valid"]:
                raise GuardrailsValidationError(
                    f"Input validation failed: {', '.join([v['type'] for v in validation_results['violations']])}"
                )
            
            return validation_results
            
        except GuardrailsValidationError:
            raise
        except Exception as e:
            logger.error(f"Error during guardrails validation: {e}")
            # On error, allow the input but log it
            validation_results["valid"] = True
            validation_results["violations"].append({
                "type": "ERROR",
                "message": "Validation error occurred",
                "details": str(e),
            })
            return validation_results
    
    def validate_answer(self, answer_text: str) -> dict[str, Any]:
        """
        Validate an answer submission.
        
        Args:
            answer_text: Answer text to validate
            
        Returns:
            Dictionary with validation results
            
        Raises:
            GuardrailsValidationError: If validation fails
        """
        return self.validate_input(
            answer_text,
            validate_pii=True,
            validate_profanity=True,
            validate_toxic=True,
        )
    
    def validate_transcription(
        self,
        transcription: str,
        min_length: int = 3,
        max_length: int = 10000,
    ) -> dict[str, Any]:
        """
        Validate a transcription with transcription-specific checks.
        
        Args:
            transcription: Transcription text to validate
            min_length: Minimum allowed length
            max_length: Maximum allowed length
            
        Returns:
            Dictionary with validation results
            
        Raises:
            GuardrailsValidationError: If validation fails
        """
        _guardrails_stats["validations"] += 1
        
        validation_results = {
            "valid": True,
            "violations": [],
            "pii_detected": False,
            "profanity_detected": False,
            "length_valid": True,
            "quality_valid": True,
        }
        
        try:
            # Length validation
            if len(transcription.strip()) < min_length:
                _guardrails_stats["violations"] += 1
                validation_results["valid"] = False
                validation_results["length_valid"] = False
                validation_results["violations"].append({
                    "type": "LENGTH",
                    "message": f"Transcription too short (minimum {min_length} characters)",
                    "details": f"Length: {len(transcription.strip())}",
                })
                logger.warning(f"Transcription too short: {len(transcription.strip())} chars")
            
            if len(transcription.strip()) > max_length:
                _guardrails_stats["violations"] += 1
                validation_results["valid"] = False
                validation_results["length_valid"] = False
                validation_results["violations"].append({
                    "type": "LENGTH",
                    "message": f"Transcription too long (maximum {max_length} characters)",
                    "details": f"Length: {len(transcription.strip())}",
                })
                logger.warning(f"Transcription too long: {len(transcription.strip())} chars")
            
            # PII Detection
            pii_detected = self._detect_pii(transcription)
            if pii_detected:
                _guardrails_stats["violations"] += 1
                _guardrails_stats["pii_detections"] += 1
                validation_results["valid"] = False
                validation_results["pii_detected"] = True
                for pii in pii_detected:
                    validation_results["violations"].append({
                        "type": "PII",
                        "message": f"{pii['type']} detected in transcription",
                        "details": f"Found {len(pii['matches'])} instance(s)",
                    })
                logger.warning(f"PII detected in transcription: {pii_detected}")
            
            # Profanity Detection
            if self._detect_profanity(transcription):
                _guardrails_stats["violations"] += 1
                _guardrails_stats["profanity_detections"] += 1
                validation_results["valid"] = False
                validation_results["profanity_detected"] = True
                validation_results["violations"].append({
                    "type": "PROFANITY",
                    "message": "Profanity detected in transcription",
                    "details": "Inappropriate language found",
                })
                logger.warning("Profanity detected in transcription")
            
            # Quality checks (basic)
            if len(transcription.strip()) < 10:
                # Very short transcriptions might be errors
                validation_results["quality_valid"] = False
                validation_results["violations"].append({
                    "type": "QUALITY",
                    "message": "Transcription may be too short",
                    "details": "Very short transcriptions might indicate transcription errors",
                })
            
            # If validation failed, raise exception
            if not validation_results["valid"]:
                raise GuardrailsValidationError(
                    f"Transcription validation failed: {', '.join([v['type'] for v in validation_results['violations']])}"
                )
            
            return validation_results
            
        except GuardrailsValidationError:
            raise
        except Exception as e:
            logger.error(f"Error during transcription validation: {e}")
            # On error, allow the transcription but log it
            validation_results["valid"] = True
            validation_results["violations"].append({
                "type": "ERROR",
                "message": "Validation error occurred",
                "details": str(e),
            })
            return validation_results
    
    def validate_feedback_structure(
        self,
        strengths: list[str],
        weaknesses: list[str],
        suggestions: list[str],
    ) -> dict[str, Any]:
        """
        Validate evaluation feedback structure.
        
        Args:
            strengths: List of strengths
            weaknesses: List of weaknesses
            suggestions: List of suggestions
            
        Returns:
            Dictionary with validation results
            
        Raises:
            GuardrailsValidationError: If validation fails
        """
        _guardrails_stats["validations"] += 1
        
        validation_results = {
            "valid": True,
            "violations": [],
            "structure_valid": True,
            "pii_detected": False,
            "quality_valid": True,
        }
        
        try:
            # Check structure
            if not isinstance(strengths, list):
                validation_results["valid"] = False
                validation_results["structure_valid"] = False
                validation_results["violations"].append({
                    "type": "STRUCTURE",
                    "message": "Strengths must be a list",
                })
            
            if not isinstance(weaknesses, list):
                validation_results["valid"] = False
                validation_results["structure_valid"] = False
                validation_results["violations"].append({
                    "type": "STRUCTURE",
                    "message": "Weaknesses must be a list",
                })
            
            if not isinstance(suggestions, list):
                validation_results["valid"] = False
                validation_results["structure_valid"] = False
                validation_results["violations"].append({
                    "type": "STRUCTURE",
                    "message": "Suggestions must be a list",
                })
            
            # Check for empty feedback (at least one field should have content)
            all_feedback = strengths + weaknesses + suggestions
            if not all_feedback or all(not item.strip() for item in all_feedback):
                validation_results["valid"] = False
                validation_results["quality_valid"] = False
                validation_results["violations"].append({
                    "type": "QUALITY",
                    "message": "Feedback is empty or all fields are empty",
                })
            
            # Check for PII in feedback
            feedback_text = " ".join(all_feedback)
            pii_detected = self._detect_pii(feedback_text)
            if pii_detected:
                _guardrails_stats["violations"] += 1
                _guardrails_stats["pii_detections"] += 1
                validation_results["valid"] = False
                validation_results["pii_detected"] = True
                for pii in pii_detected:
                    validation_results["violations"].append({
                        "type": "PII",
                        "message": f"{pii['type']} detected in feedback",
                        "details": f"Found {len(pii['matches'])} instance(s)",
                    })
                logger.warning(f"PII detected in feedback: {pii_detected}")
            
            # Check for meaningful content (not just empty strings or whitespace)
            meaningful_items = [item for item in all_feedback if item.strip()]
            if len(meaningful_items) < 2:
                # At least 2 meaningful feedback items
                validation_results["quality_valid"] = False
                validation_results["violations"].append({
                    "type": "QUALITY",
                    "message": "Feedback should contain at least 2 meaningful items",
                })
            
            # If validation failed, raise exception
            if not validation_results["valid"]:
                raise GuardrailsValidationError(
                    f"Feedback validation failed: {', '.join([v['type'] for v in validation_results['violations']])}"
                )
            
            return validation_results
            
        except GuardrailsValidationError:
            raise
        except Exception as e:
            logger.error(f"Error during feedback validation: {e}")
            # On error, allow the feedback but log it
            validation_results["valid"] = True
            validation_results["violations"].append({
                "type": "ERROR",
                "message": "Validation error occurred",
                "details": str(e),
            })
            return validation_results


def get_guardrails_stats() -> dict[str, Any]:
    """
    Get guardrails statistics.
    
    Returns:
        Dictionary with guardrails statistics
    """
    total = _guardrails_stats["validations"]
    violation_rate = (_guardrails_stats["violations"] / total * 100) if total > 0 else 0.0
    
    return {
        "validations": _guardrails_stats["validations"],
        "violations": _guardrails_stats["violations"],
        "violation_rate_percent": round(violation_rate, 2),
        "pii_detections": _guardrails_stats["pii_detections"],
        "profanity_detections": _guardrails_stats["profanity_detections"],
        "toxic_detections": _guardrails_stats["toxic_detections"],
    }


def clear_guardrails_stats():
    """Clear guardrails statistics."""
    global _guardrails_stats
    _guardrails_stats = {
        "validations": 0,
        "violations": 0,
        "pii_detections": 0,
        "profanity_detections": 0,
        "toxic_detections": 0,
    }


# Global validator instance
_validator: Optional[GuardrailsValidator] = None


def get_validator() -> GuardrailsValidator:
    """
    Get or create the global guardrails validator instance.
    
    Returns:
        GuardrailsValidator instance
    """
    global _validator
    if _validator is None:
        _validator = GuardrailsValidator()
    return _validator

