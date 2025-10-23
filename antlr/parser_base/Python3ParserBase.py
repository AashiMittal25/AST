# Python3ParserBase.py
from antlr4 import Parser

class Python3ParserBase(Parser):
    def __init__(self, input=None, output=None, *args, **kwargs):
        super().__init__(input, output, *args, **kwargs)
