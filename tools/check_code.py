"""用 Python 语法树检查手写模块、类和函数，供 VS Code 终端或 CI 执行，无第三方依赖。"""

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)


def inspect_module(file: Path) -> list[str]:
    """统计从 def 到最后一行的实际长度，包括 docstring 和中间空行。"""
    tree = ast.parse(file.read_text(encoding="utf-8-sig"))
    errors = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, *FUNCTIONS)) and not ast.get_docstring(node):
            errors.append(f"{file.name} {getattr(node, 'name', '模块')} 缺少文档")
        if isinstance(node, FUNCTIONS) and node.end_lineno - node.lineno + 1 > 30:
            errors.append(f"{file.name} {node.name} 超过 30 行")
    return errors


if __name__ == "__main__":
    sources = list((ROOT / "backend").rglob("*.py")) + list((ROOT / "tools").glob("*.py"))
    issues = [error for file in sources for error in inspect_module(file)]
    if issues:
        raise SystemExit("\n".join(issues))
    print(f"{len(sources)} 个 Python 模块通过检查")
