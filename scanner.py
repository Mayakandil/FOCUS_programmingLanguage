import re
from typing import NamedTuple, Iterator
#namedtuple --> store in a tuple as a dict type="number"

# --- 1. TOKEN DEFINITION ---
class Token(NamedTuple):
    type: str # keyword , identifier , id , string , number
    value: str
    #location of token 
    line: int 
    column: int

# --- 2. THE SCANNER ---
class FocusScriptScanner:
    def __init__(self, code):
        self.code = code
        
        # KEYWORDS (The commands)
        self.keywords = {
            'ping', 'ask', 'braincheck', 'braindump', 'backup', 'doublecheck', 
            'hyperfocus', 'step', 'snapout', 'continue',          
            'handback', 'grab', 'mission', 'end', 'in',           
            'and', 'or', 'not', 'blank', 'to', 'timer',
        }
        '''hyperfocus --> while 
        snapout--> break
        grab --> import
        '''
        
        # DATA TYPES
        self.types = {
            'whole', 'decimal', 'text', 'onoff', 'ordered_stash'
        }
        
        # BOOLEAN VALUES
        self.booleans = {'on', 'off'}

        # MOTIVATION COMMANDS 
        self.motivation_cmds = {
            'colorping'   # Print text in a specific color
        }

    def tokenize(self) -> Iterator[Token]:
        # REGEX RULES (Priority: Longest matches must be first!)
        token_specification = [
            ('COMMENT',   r'Brain note.*'),  #Comment    
            ('STRING',    r'"[^"]*"'),        
            ('NUMBER',    r'\d+(\.\d+)?'),
            ('BRAINDUMP', r'braindump[\s\S]*?end'),  #Multiple Lines Comment     
            
            # LOGIC & COMPARISONS
            ('EQ',        r'=='), 
            ('NEQ',       r'!='),
            ('LE',        r'<='),    
            ('GE',        r'>='),    
            ('ASSIGN',    r'='),     
            
            # MATH
            ('PLUS',      r'\+'),                
            ('MINUS',     r'-'),
            ('TIMES',     r'\*'),    
            ('DIVIDE',    r'/'),     
            ('MODULO',    r'%'),     
            
            # PUNCTUATION
            ('DOT',       r'\.'),
            ('LT',        r'<'),     
            ('GT',        r'>'),     
            ('LPAREN',    r'\('),                
            ('RPAREN',    r'\)'),                
            ('LBRACKET',  r'\['),                
            ('RBRACKET',  r'\]'),                
            ('COMMA',     r','),                 
            
            # IDENTIFIERS & WHITESPACE
            ('WORD',      r'[a-zA-Z_][a-zA-Z0-9_]*'), 
            ('NEWLINE',   r'\n'),                
            ('SKIP',      r'[ \t]+'),            
            ('MISMATCH',  r'.'),                 
        ]

        # COMPILE REGEX
        tok_regex = '|'.join('(?P<%s>%s)' % pair for pair in token_specification)
        #(p<name> pattern?)
        line_num = 1 # start at line 1
        line_start = 0 # start at index 0

        # SCANNING LOOP
        for mo in re.finditer(tok_regex, self.code):
            kind = mo.lastgroup # name of token kind 
            value = mo.group() # value of the token
            column = mo.start() - line_start 

            if kind == 'WORD':
                # Sort words into their specific categories
                if value in self.keywords:
                    kind = 'KEYWORD'
                elif value in self.types:
                    kind = 'TYPE'
                elif value in self.booleans:
                    kind = 'BOOLEAN'
                elif value in self.motivation_cmds:
                    kind = 'MOTIVATION'
                else:
                    kind = 'ID' # Variable names
            
            elif kind == 'NEWLINE':
                line_start = mo.end()
                line_num += 1
                continue
            
            elif kind == 'SKIP':
                continue
            
            elif kind == 'COMMENT':
                continue 
                
            elif kind == 'BRAINDUMP':
                continue

            elif kind == 'MISMATCH':
                print(f"Error: Unexpected character {value!r} on line {line_num}")
                continue

            yield Token(kind, value, line_num, column)

# --- 3. FINAL TEST CASE ---
sample_code = """
Brain note Final Check
ordered_stash colors = ["red", "blue"]

braincheck colors.pick(0) == "red"
    colorping "This is red text!"
    spark
backup
    ping "Not red."
end
"""

# --- 4. RUNNER ---
if __name__ == '__main__':
    scanner = FocusScriptScanner(sample_code)
    
    print(f"{'LINE':<5} {'TYPE':<15} {'VALUE':<20}")
    print("-" * 50)
    
    for token in scanner.tokenize():
        # Small trick to make newlines print nicely in the table
        val = token.value.replace('\n', '\\n')
        print(f"{token.line:<5} {token.type:<15} {val:<20}")