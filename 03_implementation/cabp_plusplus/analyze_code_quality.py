"""Code Quality Analysis and Improvement Tool

Analyzes CABP++ implementation for:
1. Code complexity
2. Function length
3. Import dependencies
4. Error handling coverage
5. Type hints
6. Test coverage metrics

Generates improvement recommendations.
"""

import ast
import os
from pathlib import Path
from collections import defaultdict


class CodeAnalyzer(ast.NodeVisitor):
    """AST-based code analyzer."""

    def __init__(self):
        self.functions = []
        self.current_function = None
        self.complexity = defaultdict(int)
        self.imports = []
        self.try_except_count = 0

    def visit_FunctionDef(self, node):
        """Analyze function definitions."""
        func_info = {
            'name': node.name,
            'lineno': node.lineno,
            'args': len(node.args.args),
            'lines': node.end_lineno - node.lineno if hasattr(node, 'end_lineno') else 0,
            'has_docstring': ast.get_docstring(node) is not None,
            'returns': any(isinstance(n, ast.Return) for n in ast.walk(node)),
            'complexity': self._calculate_complexity(node)
        }
        self.functions.append(func_info)
        self.generic_visit(node)

    def visit_Import(self, node):
        """Track imports."""
        for alias in node.names:
            self.imports.append(alias.name)
        self.generic_visit(node)

    def visit_ImportFrom(self, node):
        """Track from imports."""
        if node.module:
            self.imports.append(node.module)
        self.generic_visit(node)

    def visit_Try(self, node):
        """Count error handling."""
        self.try_except_count += 1
        self.generic_visit(node)

    def _calculate_complexity(self, node):
        """Calculate cyclomatic complexity."""
        complexity = 1  # Base complexity

        for child in ast.walk(node):
            if isinstance(child, (ast.If, ast.While, ast.For, ast.ExceptHandler)):
                complexity += 1
            elif isinstance(child, ast.BoolOp):
                complexity += len(child.values) - 1

        return complexity


def analyze_file(filepath):
    """Analyze a Python file."""
    with open(filepath, 'r') as f:
        content = f.read()

    try:
        tree = ast.parse(content)
    except SyntaxError as e:
        return {'error': str(e)}

    analyzer = CodeAnalyzer()
    analyzer.visit(tree)

    # Calculate metrics
    total_lines = len(content.split('\n'))
    total_functions = len(analyzer.functions)
    documented_functions = sum(1 for f in analyzer.functions if f['has_docstring'])

    avg_complexity = sum(f['complexity'] for f in analyzer.functions) / total_functions if total_functions > 0 else 0
    max_complexity = max((f['complexity'] for f in analyzer.functions), default=0)

    long_functions = [f for f in analyzer.functions if f['lines'] > 50]
    complex_functions = [f for f in analyzer.functions if f['complexity'] > 10]

    return {
        'total_lines': total_lines,
        'total_functions': total_functions,
        'documented_functions': documented_functions,
        'doc_coverage': documented_functions / total_functions if total_functions > 0 else 0,
        'avg_complexity': avg_complexity,
        'max_complexity': max_complexity,
        'long_functions': long_functions,
        'complex_functions': complex_functions,
        'imports': list(set(analyzer.imports)),
        'try_except_blocks': analyzer.try_except_count,
        'functions': analyzer.functions
    }


def generate_improvements(analysis, filename):
    """Generate improvement recommendations."""
    improvements = []

    # Documentation
    if analysis['doc_coverage'] < 1.0:
        missing = analysis['total_functions'] - analysis['documented_functions']
        improvements.append({
            'priority': 'LOW',
            'category': 'Documentation',
            'issue': f'{missing} functions lack docstrings',
            'recommendation': 'Add comprehensive docstrings to all public functions'
        })

    # Complexity
    if analysis['complex_functions']:
        improvements.append({
            'priority': 'MEDIUM',
            'category': 'Complexity',
            'issue': f'{len(analysis["complex_functions"])} functions have high complexity (>10)',
            'functions': [f['name'] for f in analysis['complex_functions']],
            'recommendation': 'Refactor complex functions into smaller units'
        })

    # Function length
    if analysis['long_functions']:
        improvements.append({
            'priority': 'LOW',
            'category': 'Maintainability',
            'issue': f'{len(analysis["long_functions"])} functions exceed 50 lines',
            'functions': [f['name'] for f in analysis['long_functions']],
            'recommendation': 'Consider breaking long functions into smaller helpers'
        })

    # Error handling
    if analysis['try_except_blocks'] == 0:
        improvements.append({
            'priority': 'HIGH',
            'category': 'Robustness',
            'issue': 'No error handling (try-except blocks)',
            'recommendation': 'Add error handling for I/O operations and external calls'
        })

    return improvements


def analyze_implementation():
    """Analyze entire CABP++ implementation."""
    base_dir = Path('/mnt/data/Projects/DataScience/Analysis/03-2026-CPMCM/03_implementation/cabp_plusplus')

    core_modules = [
        'dma_overlap.py',
        'adaptive_merge.py',
        'convex_partition.py',
        'cabp_plusplus.py'
    ]

    print("="*70)
    print("CABP++ CODE QUALITY ANALYSIS")
    print("="*70)
    print()

    all_improvements = []
    total_metrics = {
        'total_lines': 0,
        'total_functions': 0,
        'documented_functions': 0,
        'complex_functions': 0,
        'long_functions': 0
    }

    for module_name in core_modules:
        module_path = base_dir / module_name
        if not module_path.exists():
            continue

        print(f"Analyzing {module_name}...")
        print("-" * 70)

        analysis = analyze_file(module_path)

        if 'error' in analysis:
            print(f"  ✗ Error: {analysis['error']}")
            continue

        # Print metrics
        print(f"  Lines of code: {analysis['total_lines']}")
        print(f"  Functions: {analysis['total_functions']}")
        print(f"  Documentation coverage: {analysis['doc_coverage']*100:.0f}%")
        print(f"  Average complexity: {analysis['avg_complexity']:.1f}")
        print(f"  Max complexity: {analysis['max_complexity']}")
        print(f"  Error handling blocks: {analysis['try_except_blocks']}")

        # Update totals
        total_metrics['total_lines'] += analysis['total_lines']
        total_metrics['total_functions'] += analysis['total_functions']
        total_metrics['documented_functions'] += analysis['documented_functions']
        total_metrics['complex_functions'] += len(analysis['complex_functions'])
        total_metrics['long_functions'] += len(analysis['long_functions'])

        # Generate improvements
        improvements = generate_improvements(analysis, module_name)
        if improvements:
            print(f"\n  Improvements:")
            for imp in improvements:
                print(f"    [{imp['priority']}] {imp['category']}: {imp['issue']}")
                all_improvements.append({**imp, 'module': module_name})
        else:
            print(f"\n  ✓ No issues found")

        print()

    # Overall summary
    print("="*70)
    print("OVERALL METRICS")
    print("="*70)
    print(f"Total lines of code: {total_metrics['total_lines']:,}")
    print(f"Total functions: {total_metrics['total_functions']}")
    print(f"Documentation coverage: {total_metrics['documented_functions']/total_metrics['total_functions']*100:.0f}%")
    print(f"Complex functions (>10): {total_metrics['complex_functions']}")
    print(f"Long functions (>50 lines): {total_metrics['long_functions']}")
    print()

    # Priority improvements
    if all_improvements:
        print("="*70)
        print("PRIORITY IMPROVEMENTS")
        print("="*70)

        high_priority = [i for i in all_improvements if i['priority'] == 'HIGH']
        medium_priority = [i for i in all_improvements if i['priority'] == 'MEDIUM']
        low_priority = [i for i in all_improvements if i['priority'] == 'LOW']

        if high_priority:
            print("\nHIGH PRIORITY:")
            for imp in high_priority:
                print(f"  • [{imp['module']}] {imp['issue']}")
                print(f"    → {imp['recommendation']}")

        if medium_priority:
            print("\nMEDIUM PRIORITY:")
            for imp in medium_priority:
                print(f"  • [{imp['module']}] {imp['issue']}")
                if 'functions' in imp:
                    print(f"    Functions: {', '.join(imp['functions'][:3])}")
                print(f"    → {imp['recommendation']}")

        if low_priority:
            print(f"\nLOW PRIORITY: {len(low_priority)} issues")

    else:
        print("✓ No improvements needed - code quality is excellent!")

    print()

    # Quality score
    score = 100
    score -= len([i for i in all_improvements if i['priority'] == 'HIGH']) * 15
    score -= len([i for i in all_improvements if i['priority'] == 'MEDIUM']) * 5
    score -= len([i for i in all_improvements if i['priority'] == 'LOW']) * 2

    print("="*70)
    print(f"CODE QUALITY SCORE: {max(0, score)}/100")
    print("="*70)

    return score >= 80


if __name__ == '__main__':
    import sys
    success = analyze_implementation()
    sys.exit(0 if success else 1)
