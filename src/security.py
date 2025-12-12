import re
from typing import List


class SecurityValidator:
    
    FORBIDDEN_KEYWORDS = [
        'import',
        'exec',
        'eval',
        '__',  
        'open',
        'file',
        'write',
        'read',
        'os.',
        'sys.',
        'subprocess',
        'pickle',
        'shelve',
        'marshal',
        'globals',
        'locals',
        'vars',
        'dir',
        'compile',
        'input',
        'raw_input',
    ]
    
    FILE_OPERATIONS = [
        'to_csv',
        'to_excel',
        'to_json',
        'to_pickle',
        'to_sql',
        'to_hdf',
        'read_csv',
        'read_excel',
        'read_json',
        'read_pickle',
        'read_sql',
        'read_hdf',
    ]
    
    NETWORK_OPERATIONS = [
        'requests',
        'urllib',
        'http',
        'socket',
        'ftplib',
    ]
    
    ALLOWED_OPERATIONS = [
        'df',
        'pd',
        'sum',
        'mean',
        'median',
        'std',
        'count',
        'min',
        'max',
        'abs',
        'groupby',
        'sort_values',
        'head',
        'tail',
        'iloc',
        'loc',
        'query',
        'filter',
        'apply',
        'agg',
        'aggregate',
        'value_counts',
        'unique',
        'nunique',
        'describe',
        'str.',
        'contains',
        'datetime',
        'timedelta',
    ]
    
    def __init__(self):
        pass
    
    def validate_code(self, code: str) -> bool:
        """Validate the generated pandas code for security"""
        code_lower = code.lower()
        
        for keyword in self.FORBIDDEN_KEYWORDS:
            if keyword in code_lower:
                raise SecurityError(
                    f"Forbidden operation detected: '{keyword}'. "
                    f"This operation is not allowed for security reasons."
                )
        
        for operation in self.FILE_OPERATIONS:
            if operation in code_lower:
                raise SecurityError(
                    f"File operation detected: '{operation}'. "
                    f"File system access is not allowed."
                )
        
        for operation in self.NETWORK_OPERATIONS:
            if operation in code_lower:
                raise SecurityError(
                    f"Network operation detected: '{operation}'. "
                    f"Network access is not allowed."
                )
        
        self._check_suspicious_patterns(code)
        
        self._validate_syntax(code)
        
        return True
    
    def _check_suspicious_patterns(self, code: str):
        
        if ';' in code and not code.strip().endswith(';'):
            raise SecurityError(
                "Multiple statements detected. Only single expressions are allowed."
            )
        
        if re.search(r'\bdf\s*=', code):
            raise SecurityError(
                "Assignment to 'df' is not allowed. Code should return a value."
            )
        
        if 'lambda' in code.lower():
            lambda_content = re.findall(r'lambda[^:]*:(.*?)(?:\.|\)|,|$)', code)
            for content in lambda_content:
                for keyword in self.FORBIDDEN_KEYWORDS[:5]: 
                    if keyword in content.lower():
                        raise SecurityError(
                            f"Suspicious lambda operation: '{keyword}'"
                        )
    
    def _validate_syntax(self, code: str):
        
        if code.count('(') != code.count(')'):
            raise SecurityError(
                "Unbalanced parentheses in code"
            )
        
        if code.count('[') != code.count(']'):
            raise SecurityError(
                "Unbalanced brackets in code"
            )
        
        if code.count('{') != code.count('}'):
            raise SecurityError(
                "Unbalanced braces in code"
            )
    
    def sanitize_user_input(self, user_input: str) -> str:
        
        sanitized = user_input.strip()
        
        sanitized = sanitized.replace('\x00', '')
        
        max_length = 500
        if len(sanitized) > max_length:
            sanitized = sanitized[:max_length]
        
        return sanitized


class SecurityError(Exception):
    pass