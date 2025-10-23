import sys
import os

# Add the necessary paths to sys.path
current_dir = os.path.dirname(__file__)
antlr_output_dir = os.path.join(current_dir, "antlr", "output")
antlr_parser_base_dir = os.path.join(current_dir, "antlr", "parser_base")

sys.path.insert(0, antlr_output_dir)
sys.path.insert(0, antlr_parser_base_dir)

from antlr4 import *
from antlr4.tree.Tree import TerminalNodeImpl

# Import the generated lexer, parser, and visitor
from Python3Lexer import Python3Lexer
from Python3Parser import Python3Parser
from Python3ParserVisitor import Python3ParserVisitor

# Path to your chatbot source folder
CHATBOT_FOLDER = "C:/Users/aasmitta/Downloads/Multiagent_chatbot/chatbot"

def parse_file(file_path):
    """Parse a single Python file and return its AST."""
    input_stream = FileStream(file_path, encoding='utf-8')
    lexer = Python3Lexer(input_stream)
    stream = CommonTokenStream(lexer)
    parser = Python3Parser(stream)
    tree = parser.file_input()  # root rule for Python grammar
    return tree, parser

def print_ast(node, parser, indent=""):
    """Recursively print the AST."""
    if isinstance(node, TerminalNodeImpl):
        print(f"{indent}{node.getText()}")
    else:
        # Get rule name for non-terminal nodes
        try:
            rule_name = parser.ruleNames[node.getRuleIndex()]
        except:
            rule_name = str(node)
        print(f"{indent}{rule_name}")
        for child in node.getChildren():
            print_ast(child, parser, indent + "  ")

def main():
    for root, _, files in os.walk(CHATBOT_FOLDER):
        for file in files:
            if file.endswith(".py"):
                file_path = os.path.join(root, file)
                print(f"\n=== AST for {file_path} ===\n")
                try:
                    tree, parser = parse_file(file_path)
                    print_ast(tree, parser)
                except Exception as e:
                    print(f"Error parsing {file_path}: {e}")

if __name__ == "__main__":
    main()
