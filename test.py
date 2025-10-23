import sys
import os

# Add paths
current_dir = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(current_dir, "antlr", "output"))
sys.path.insert(0, os.path.join(current_dir, "antlr", "parser_base"))

from antlr4 import *
from Python3Lexer import Python3Lexer
from Python3Parser import Python3Parser

def test_simple():
    # Test with simple Python code
    code = "print('hello')"
    input_stream = InputStream(code)
    lexer = Python3Lexer(input_stream)
    stream = CommonTokenStream(lexer)
    parser = Python3Parser(stream)
    tree = parser.file_input()
    
    print("Parse tree:", tree.toStringTree(recog=parser))

if __name__ == "__main__":
    test_simple()
