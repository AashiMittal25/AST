import json
import sys
import os

# Add paths
current_dir = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(current_dir, "antlr", "output"))
sys.path.insert(0, os.path.join(current_dir, "antlr", "parser_base"))

from antlr4 import FileStream, CommonTokenStream
from Python3Lexer import Python3Lexer
from Python3Parser import Python3Parser

# ---------- Helper function ----------
def tree_to_dict(node, parser):
    from antlr4.tree.Tree import TerminalNodeImpl

    if isinstance(node, TerminalNodeImpl):
        text = node.getText()
        if text in ("<missing>", "<INVALID>"):
            return None
        return {"type": "terminal", "text": text}

    result = {"type": type(node).__name__, "children": []}

    for child in node.getChildren():
        child_dict = tree_to_dict(child, parser)
        if child_dict:
            result["children"].append(child_dict)

    if not result["children"]:
        result.pop("children")

    return result

# ---------- Main part ----------
python_file_path = "chatbot/main.py"  # change this path for other files

input_stream = FileStream(python_file_path, encoding='utf-8')
lexer = Python3Lexer(input_stream)
tokens = CommonTokenStream(lexer)
parser = Python3Parser(tokens)
tree = parser.file_input()

ast_dict = tree_to_dict(tree, parser)

json_file_path = "chatbot/main_ast.json"
with open(json_file_path, "w", encoding="utf-8") as f:
    json.dump(ast_dict, f, indent=2)

print(f"AST JSON saved to {json_file_path}")
