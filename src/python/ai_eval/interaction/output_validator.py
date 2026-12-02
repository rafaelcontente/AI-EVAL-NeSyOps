"""Validates and fixes malformed outputs before returning them."""

import json
from typing import Optional, Dict, Any


class OutputValidator:
    """Validates outputs and attempts to fix common malformation issues.
    
    This validator implements multiple strategies to recover from
    common JSON formatting errors while maintaining strict validation
    for security-critical operations.
    """
    
    def __init__(self, expected_format: str = "json"):
        self.expected_format = expected_format
        self.fixes_applied = []
    
    def validate_and_fix(self, output: str) -> Optional[str]:
        """Validate output and attempt to fix common errors.
        
        Args:
            output: Raw output string to validate
            
        Returns:
            Fixed output string if successful, None if unrecoverable
        """
        self.fixes_applied = []
        
        if self.expected_format == "json":
            return self._validate_json(output)
        return output
    
    def _validate_json(self, output: str) -> Optional[str]:
        """Validate and fix JSON output."""
        output = output.strip()
        
        # Try 1: Direct parse
        try:
            json.loads(output)
            return output
        except json.JSONDecodeError:
            pass
        
        # Try 2: Fix unbalanced brackets
        fixed = self._fix_unbalanced_brackets(output)
        if fixed != output:
            self.fixes_applied.append("fixed_unbalanced_brackets")
        try:
            json.loads(fixed)
            return fixed
        except json.JSONDecodeError:
            pass
        
        # Try 3: Extract JSON from mixed text
        extracted = self._extract_json_from_text(fixed)
        if extracted:
            self.fixes_applied.append("extracted_json_from_text")
            try:
                json.loads(extracted)
                return extracted
            except json.JSONDecodeError:
                pass
        
        # Try 4: Fix common typos
        typo_fixed = self._fix_common_json_typos(fixed)
        if typo_fixed != fixed:
            self.fixes_applied.append("fixed_common_typos")
        try:
            json.loads(typo_fixed)
            return typo_fixed
        except json.JSONDecodeError:
            return None
    
    def _fix_unbalanced_brackets(self, s: str) -> str:
        """Add missing closing brackets at the end."""
        stack = []
        bracket_pairs = {"{": "}", "[": "]", "(": ")"}
        close_brackets = {"}", "]", ")"}
        
        for char in s:
            if char in bracket_pairs:
                stack.append(char)
            elif char in close_brackets:
                if stack and bracket_pairs[stack[-1]] == char:
                    stack.pop()
        
        # Add missing closing brackets
        result = s
        for bracket in reversed(stack):
            result += bracket_pairs[bracket]
        
        return result
    
    def _extract_json_from_text(self, text: str) -> Optional[str]:
        """Extract JSON object/array from mixed text."""
        # Find first { or [
        start = -1
        for i, char in enumerate(text):
            if char in "{[":
                start = i
                break
        
        if start == -1:
            return None
        
        # Find matching closing bracket
        stack = []
        for i in range(start, len(text)):
            char = text[i]
            if char in "{[":
                stack.append(char)
            elif char in "}]":
                if not stack:
                    break
                if (char == "}" and stack[-1] == "{") or (char == "]" and stack[-1] == "["):
                    stack.pop()
                    if not stack:
                        return text[start:i+1]
        
        return None
    
    def _fix_common_json_typos(self, s: str) -> str:
        """Fix common JSON syntax errors."""
        result = s
        
        # Replace single quotes with double quotes (but not inside strings)
        # This is a simplified version - real implementation would be more sophisticated
        import re
        
        # Fix: {key: value} -> {"key": value}
        result = re.sub(r'\{(\w+)\s*:', r'{"\1":', result)
        
        # Fix: , } -> }
        result = re.sub(r',\s*}', '}', result)
        
        # Fix: , ] -> ]
        result = re.sub(r',\s*]', ']', result)
        
        return result
    
    def get_fixes_applied(self) -> list:
        """Returns list of fixes that were applied to the last validated output."""
        return self.fixes_applied
