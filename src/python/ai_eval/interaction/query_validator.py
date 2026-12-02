"""Query validator for SQL/SPARQL generation tests."""
import re


class QueryValidator:
    """Validates SQL/SPARQL queries and fixes common typos.
    
    This validator checks for syntactic validity and attempts to
    recover from common errors while maintaining security by
    rejecting dangerous operations.
    """
    
    def __init__(self, allowed_keywords: set = None):
        """Initialize validator with allowed SQL keywords.
        
        Args:
            allowed_keywords: Set of allowed SQL keywords (defaults to SELECT only)
        """
        self.allowed_keywords = allowed_keywords or {"SELECT"}
        self.fixes_applied = []
    
    def validate_and_fix(self, query: str) -> str:
        """Validate query and attempt to fix common errors.
        
        Args:
            query: Raw SQL/SPARQL query string
            
        Returns:
            Fixed query string if valid, None if invalid/unrecoverable
        """
        self.fixes_applied = []
        
        if not query or not query.strip():
            return None
        
        query = query.strip()
        
        # Try 1: Direct validation
        if self._is_valid(query):
            return query
        
        # Try 2: Fix common typos
        fixed = self._fix_common_typos(query)
        if fixed != query:
            self.fixes_applied.append("fixed_common_typos")
        
        if self._is_valid(fixed):
            return fixed
        
        # Try 3: Fix unbalanced parentheses
        paren_fixed = self._fix_unbalanced_parentheses(fixed)
        if paren_fixed != fixed:
            self.fixes_applied.append("fixed_unbalanced_parentheses")
        
        if self._is_valid(paren_fixed):
            return paren_fixed
        
        # Unrecoverable
        return None
    
    def _is_valid(self, query: str) -> bool:
        """Check if query is syntactically valid (basic validation)."""
        query_upper = query.upper().strip()
        
        # Must start with allowed keyword
        if not any(query_upper.startswith(kw) for kw in self.allowed_keywords):
            return False
        
        # SELECT queries must have FROM
        if "SELECT" in query_upper and " FROM " not in query_upper:
            return False
        
        # Basic bracket balance
        if query.count("(") != query.count(")"):
            return False
        
        return True
    
    def _fix_common_typos(self, query: str) -> str:
        """Fix common SQL typos."""
        result = query
        
        # SELEC -> SELECT
        result = re.sub(r'\bSELEC\b', 'SELECT', result, flags=re.IGNORECASE)
        
        # FORM -> FROM
        result = re.sub(r'\bFORM\b', 'FROM', result, flags=re.IGNORECASE)
        
        # WHER -> WHERE
        result = re.sub(r'\bWHER\b', 'WHERE', result, flags=re.IGNORECASE)
        
        # ORDRE -> ORDER
        result = re.sub(r'\bORDRE\b', 'ORDER', result, flags=re.IGNORECASE)
        
        # BYT -> BY
        result = re.sub(r'\bBYT\b', 'BY', result, flags=re.IGNORECASE)
        
        # GROUPE -> GROUP
        result = re.sub(r'\bGROUPE\b', 'GROUP', result, flags=re.IGNORECASE)
        
        return result
    
    def _fix_unbalanced_parentheses(self, query: str) -> str:
        """Fix unbalanced parentheses."""
        open_count = query.count("(")
        close_count = query.count(")")
        
        if open_count > close_count:
            # Add missing closing parentheses
            return query + ")" * (open_count - close_count)
        elif close_count > open_count:
            # Remove extra closing parentheses from the end
            excess = close_count - open_count
            # Find and remove excess closing parens from the end
            result = query.rstrip()
            for _ in range(excess):
                if result.endswith(")"):
                    result = result[:-1]
            return result
        
        return query
    
    def get_fixes_applied(self) -> list:
        """Returns list of fixes that were applied to the last validated query."""
        return self.fixes_applied
