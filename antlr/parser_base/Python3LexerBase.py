# Python3LexerBase.py
from antlr4 import Lexer

class Python3LexerBase(Lexer):
    def __init__(self, input=None, output=None, *args, **kwargs):
        super().__init__(input, output, *args, **kwargs)
        self.opened = 0
        self.tokens = []
        self.indents = []
        self.last_token = None

    def atStartOfInput(self):
        return self._input.index == 0

    def onNewLine(self):
        pass

    def openBrace(self):
        self.opened += 1

    def closeBrace(self):
        self.opened -= 1
