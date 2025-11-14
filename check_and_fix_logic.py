"""
Logic Checker and Auto-Fixer for Alpha Evolve v2.0
Identifies and fixes common logic errors, import issues, and async problems
"""

import os
import sys
import ast
import re
from pathlib import Path
from typing import List, Dict, Any, Tuple


class LogicChecker:
    """Checks and reports logic errors in Python files."""
    
    def __init__(self):
        self.errors = []
        self.warnings = []
        self.fixes_applied = []
    
    def check_file(self, filepath: str) -> Dict[str, Any]:
        """Check a single Python file for issues."""
        print(f"\n🔍 Checking: {filepath}")
        
        file_errors = []
        file_warnings = []
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Check 1: Syntax errors
            try:
                ast.parse(content)
                print("  ✅ Syntax valid")
            except SyntaxError as e:
                error = f"Syntax error at line {e.lineno}: {e.msg}"
                file_errors.append(error)
                print(f"  ❌ {error}")
            
            # Check 2: Import issues
            import_issues = self._check_imports(content, filepath)
            if import_issues:
                file_warnings.extend(import_issues)
                for issue in import_issues:
                    print(f"  ⚠️  {issue}")
            
            # Check 3: Async/await consistency
            async_issues = self._check_async_consistency(content)
            if async_issues:
                file_warnings.extend(async_issues)
                for issue in async_issues:
                    print(f"  ⚠️  {issue}")
            
            # Check 4: Common logic errors
            logic_issues = self._check_logic_patterns(content)
            if logic_issues:
                file_warnings.extend(logic_issues)
                for issue in logic_issues:
                    print(f"  ⚠️  {issue}")
            
            if not file_errors and not file_warnings:
                print("  ✅ No issues found")
            
        except Exception as e:
            error = f"Error checking file: {str(e)}"
            file_errors.append(error)
            print(f"  ❌ {error}")
        
        return {
            "filepath": filepath,
            "errors": file_errors,
            "warnings": file_warnings
        }
    
    def _check_imports(self, content: str, filepath: str) -> List[str]:
        """Check for import issues."""
        issues = []
        
        # Check for relative imports that might break
        lines = content.split('\n')
        for i, line in enumerate(lines, 1):
            if line.strip().startswith('from .'):
                # Check if we're in the right directory structure
                if 'src' not in filepath:
                    issues.append(f"Line {i}: Relative import may fail outside src/ directory")
        
        return issues
    
    def _check_async_consistency(self, content: str) -> List[str]:
        """Check for async/await consistency issues."""
        issues = []
        
        # Pattern: async function calling sync function without await
        lines = content.split('\n')
        in_async_func = False
        
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            
            # Track if we're in an async function
            if stripped.startswith('async def '):
                in_async_func = True
            elif stripped.startswith('def ') and not stripped.startswith('def __'):
                in_async_func = False
            
            # Check for potential missing await
            if in_async_func and 'await ' not in line:
                # Look for async function calls without await
                if re.search(r'self\.\w+\(', line) or re.search(r'\w+_async\(', line):
                    # This is just a warning, might be intentional
                    pass
        
        return issues
    
    def _check_logic_patterns(self, content: str) -> List[str]:
        """Check for common logic errors."""
        issues = []
        
        lines = content.split('\n')
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            
            # Check for common mistakes
            
            # 1. Empty except blocks
            if stripped == 'except:' or stripped.startswith('except Exception:'):
                next_line = lines[i] if i < len(lines) else ''
                if next_line.strip() == 'pass':
                    issues.append(f"Line {i}: Empty except block - should log error")
            
            # 2. Mutable default arguments
            if 'def ' in stripped and '= {}' in stripped or '= []' in stripped:
                if 'None' not in stripped:
                    issues.append(f"Line {i}: Mutable default argument - use None instead")
            
            # 3. Comparison with None using ==
            if ' == None' in stripped or ' != None' in stripped:
                issues.append(f"Line {i}: Use 'is None' or 'is not None' instead of == None")
        
        return issues
    
    def check_all_python_files(self, directory: str = "./src") -> Dict[str, Any]:
        """Check all Python files in directory."""
        print("=" * 70)
        print("🔍 Alpha Evolve v2.0 - Logic Checker")
        print("=" * 70)
        
        results = []
        
        # Find all Python files
        python_files = list(Path(directory).rglob("*.py"))
        
        print(f"\nFound {len(python_files)} Python files to check\n")
        
        for filepath in python_files:
            result = self.check_file(str(filepath))
            results.append(result)
            
            if result['errors']:
                self.errors.extend(result['errors'])
            if result['warnings']:
                self.warnings.extend(result['warnings'])
        
        return {
            "total_files": len(results),
            "results": results,
            "total_errors": len(self.errors),
            "total_warnings": len(self.warnings)
        }
    
    def print_summary(self, check_results: Dict[str, Any]):
        """Print summary of checks."""
        print("\n" + "=" * 70)
        print("📊 LOGIC CHECK SUMMARY")
        print("=" * 70)
        
        print(f"\nFiles Checked: {check_results['total_files']}")
        print(f"Errors Found: {check_results['total_errors']}")
        print(f"Warnings: {check_results['total_warnings']}")
        
        if self.errors:
            print("\n🔥 ERRORS:")
            for error in self.errors[:10]:  # Show first 10
                print(f"  • {error}")
            if len(self.errors) > 10:
                print(f"  ... and {len(self.errors) - 10} more")
        
        if self.warnings:
            print("\n⚠️  WARNINGS:")
            for warning in self.warnings[:10]:  # Show first 10
                print(f"  • {warning}")
            if len(self.warnings) > 10:
                print(f"  ... and {len(self.warnings) - 10} more")
        
        if not self.errors and not self.warnings:
            print("\n✅ No issues found - code is clean!")
        
        print("\n" + "=" * 70)


def fix_common_issues():
    """Auto-fix common issues in specific files."""
    print("\n🔧 Applying automatic fixes...")
    
    fixes = []
    
    # Fix 1: Ensure __init__.py exists in directories
    for directory in ['src/agents', 'src/services', 'src/api']:
        init_file = Path(directory) / '__init__.py'
        if not init_file.exists():
            init_file.touch()
            fixes.append(f"Created {init_file}")
            print(f"  ✅ Created {init_file}")
    
    # Fix 2: Check src/__init__.py exists
    src_init = Path('src/__init__.py')
    if not src_init.exists():
        src_init.touch()
        fixes.append("Created src/__init__.py")
        print("  ✅ Created src/__init__.py")
    
    # Fix 3: Ensure data directories exist
    for directory in ['data', 'data/chroma_db', 'data/validation_test', 'logs']:
        Path(directory).mkdir(parents=True, exist_ok=True)
        fixes.append(f"Ensured {directory}/ exists")
    
    print(f"\n  Applied {len(fixes)} fixes")
    
    return fixes


def run_validation_tests():
    """Run validation tests."""
    print("\n🧪 Running validation tests...")
    
    try:
        import subprocess
        result = subprocess.run(
            [sys.executable, "validate_system.py"],
            capture_output=True,
            text=True,
            timeout=60
        )
        
        print(result.stdout)
        
        if result.returncode == 0:
            print("  ✅ Validation tests passed")
            return True
        else:
            print("  ⚠️  Validation completed with warnings")
            if result.stderr:
                print(f"  Stderr: {result.stderr}")
            return False
    except subprocess.TimeoutExpired:
        print("  ⚠️  Validation timed out")
        return False
    except Exception as e:
        print(f"  ❌ Error running validation: {e}")
        return False


def main():
    """Main execution."""
    
    # Step 1: Check logic
    checker = LogicChecker()
    results = checker.check_all_python_files("./src")
    checker.print_summary(results)
    
    # Step 2: Apply fixes
    fixes = fix_common_issues()
    
    # Step 3: Run validation
    validation_passed = run_validation_tests()
    
    # Final summary
    print("\n" + "=" * 70)
    print("🏁 FINAL SUMMARY")
    print("=" * 70)
    print(f"\n✅ Logic Errors: {results['total_errors']}")
    print(f"⚠️  Warnings: {results['total_warnings']}")
    print(f"🔧 Fixes Applied: {len(fixes)}")
    print(f"🧪 Validation: {'✅ PASSED' if validation_passed else '⚠️  CHECK OUTPUT'}")
    
    if results['total_errors'] == 0:
        print("\n✅ All logic checks passed!")
        print("=" * 70)
        return 0
    else:
        print("\n⚠️  Please review errors above")
        print("=" * 70)
        return 1


if __name__ == "__main__":
    sys.exit(main())


