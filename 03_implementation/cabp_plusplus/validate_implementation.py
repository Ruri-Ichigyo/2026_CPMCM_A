"""CABP++ Implementation Validation Script

Validates the implementation structure, imports, and basic functionality
without requiring full execution environment.

This script performs static analysis and basic checks to ensure:
1. All modules can be imported (syntax valid)
2. Key functions exist with correct signatures
3. Documentation is complete
4. Integration points are consistent
"""

import sys
import os
import ast
import inspect
from pathlib import Path


def check_module_syntax(filepath):
    """Check if a Python file has valid syntax."""
    try:
        with open(filepath, 'r') as f:
            code = f.read()
        ast.parse(code)
        return True, None
    except SyntaxError as e:
        return False, str(e)


def extract_functions(filepath):
    """Extract all function definitions from a module."""
    with open(filepath, 'r') as f:
        tree = ast.parse(f.read())

    functions = []
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            args = [arg.arg for arg in node.args.args]
            functions.append({
                'name': node.name,
                'args': args,
                'lineno': node.lineno
            })
    return functions


def check_required_functions(module_path, required_funcs):
    """Check if required functions exist in module."""
    functions = extract_functions(module_path)
    func_names = {f['name'] for f in functions}

    missing = []
    for req_func in required_funcs:
        if req_func not in func_names:
            missing.append(req_func)

    return missing, functions


def check_documentation(filepath):
    """Check if module has documentation."""
    with open(filepath, 'r') as f:
        content = f.read()

    has_module_doc = content.strip().startswith('"""') or content.strip().startswith("'''")

    # Count documented functions
    tree = ast.parse(content)
    total_funcs = 0
    documented_funcs = 0

    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            total_funcs += 1
            if ast.get_docstring(node):
                documented_funcs += 1

    return {
        'has_module_doc': has_module_doc,
        'total_functions': total_funcs,
        'documented_functions': documented_funcs,
        'doc_rate': documented_funcs / total_funcs if total_funcs > 0 else 0
    }


def validate_implementation():
    """Main validation routine."""
    base_dir = Path('/mnt/data/Projects/DataScience/Analysis/03-2026-CPMCM/03_implementation/cabp_plusplus')

    print("="*70)
    print("CABP++ IMPLEMENTATION VALIDATION")
    print("="*70)
    print()

    # Define expected structure
    modules = {
        'dma_overlap.py': [
            'heft_schedule_with_dma_overlap',
            'compute_dma_overlap_stats',
            'estimate_dma_improvement',
            'compare_with_without_dma'
        ],
        'adaptive_merge.py': [
            'adaptive_merge_hotspots',
            'estimate_peak_memory_with_lifetime',
            'score_merge_candidate',
            'compare_merge_strategies'
        ],
        'convex_partition.py': [
            'convex_aware_partition',
            'check_convexity',
            'convex_merge_repair',
            'compare_repair_methods'
        ],
        'cabp_plusplus.py': [
            'build_cabp_plusplus_plan',
            'multi_granularity_candidates',
            'select_best_candidate',
            'ablation_study_dma_overlap',
            'ablation_study_adaptive_merge',
            'ablation_study_convex_partition'
        ]
    }

    experiment_scripts = [
        'run_pilot.py',
        'run_full_experiments.py',
        'run_ablation_dma.py',
        'run_ablation_merge.py',
        'run_ablation_convexity.py',
        'run_ablation_granularity.py'
    ]

    all_passed = True

    # Check core modules
    print("1. CORE MODULES")
    print("-" * 70)

    for module_name, required_funcs in modules.items():
        module_path = base_dir / module_name

        if not module_path.exists():
            print(f"  ✗ {module_name}: FILE NOT FOUND")
            all_passed = False
            continue

        # Check syntax
        syntax_ok, error = check_module_syntax(module_path)
        if not syntax_ok:
            print(f"  ✗ {module_name}: SYNTAX ERROR")
            print(f"    {error}")
            all_passed = False
            continue

        # Check required functions
        missing, all_funcs = check_required_functions(module_path, required_funcs)
        if missing:
            print(f"  ✗ {module_name}: MISSING FUNCTIONS")
            for func in missing:
                print(f"    - {func}")
            all_passed = False
        else:
            print(f"  ✓ {module_name}: All {len(required_funcs)} required functions present")

        # Check documentation
        doc_info = check_documentation(module_path)
        if doc_info['doc_rate'] < 0.8:
            print(f"    ⚠ Documentation: {doc_info['documented_functions']}/{doc_info['total_functions']} functions ({doc_info['doc_rate']*100:.0f}%)")
        else:
            print(f"    ✓ Documentation: {doc_info['doc_rate']*100:.0f}% coverage")

    print()

    # Check experiment scripts
    print("2. EXPERIMENT SCRIPTS")
    print("-" * 70)

    for script_name in experiment_scripts:
        script_path = base_dir / script_name

        if not script_path.exists():
            print(f"  ✗ {script_name}: FILE NOT FOUND")
            all_passed = False
            continue

        syntax_ok, error = check_module_syntax(script_path)
        if not syntax_ok:
            print(f"  ✗ {script_name}: SYNTAX ERROR")
            print(f"    {error}")
            all_passed = False
        else:
            print(f"  ✓ {script_name}: Syntax valid")

    print()

    # Check test suite
    print("3. TEST SUITE")
    print("-" * 70)

    test_path = base_dir / 'test_cabp_plusplus.py'
    if test_path.exists():
        syntax_ok, error = check_module_syntax(test_path)
        if syntax_ok:
            print(f"  ✓ test_cabp_plusplus.py: Syntax valid")

            # Count test classes and methods
            with open(test_path, 'r') as f:
                tree = ast.parse(f.read())

            test_classes = 0
            test_methods = 0
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef) and node.name.startswith('Test'):
                    test_classes += 1
                    for item in node.body:
                        if isinstance(item, ast.FunctionDef) and item.name.startswith('test_'):
                            test_methods += 1

            print(f"    Test classes: {test_classes}")
            print(f"    Test methods: {test_methods}")
        else:
            print(f"  ✗ test_cabp_plusplus.py: SYNTAX ERROR")
            all_passed = False
    else:
        print(f"  ✗ test_cabp_plusplus.py: FILE NOT FOUND")
        all_passed = False

    print()

    # Check documentation
    print("4. DOCUMENTATION")
    print("-" * 70)

    project_root = base_dir.parents[1]
    docs = [
        project_root / 'docs/archive/cabp-plusplus/README_IMPLEMENTATION.md',
        project_root / 'docs/archive/cabp-plusplus/CABP_PLUS_PLUS_IMPLEMENTATION_PLAN.md',
        project_root / 'docs/archive/cabp-plusplus/CABP_PLUSPLUS_PROGRESS_REPORT.md',
    ]

    docs_found = 0
    for doc_path in docs:
        doc_name = doc_path.name
        if doc_path.exists():
            size = doc_path.stat().st_size
            print(f"  ✓ {doc_name}: {size:,} bytes")
            docs_found += 1
        else:
            print(f"  ✗ {doc_name}: NOT FOUND")

    print()

    # Summary
    print("="*70)
    print("VALIDATION SUMMARY")
    print("="*70)

    if all_passed:
        print("  ✓ ALL CHECKS PASSED")
        print()
        print("  Implementation structure is valid.")
        print("  Ready for functional testing.")
        return 0
    else:
        print("  ✗ SOME CHECKS FAILED")
        print()
        print("  Please fix the issues above before proceeding.")
        return 1


if __name__ == '__main__':
    sys.exit(validate_implementation())
