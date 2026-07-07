from dataclasses import dataclass
from scanner import Token


@dataclass
class STNode:
    type: str
    value: str = ""
    dtype: str = ""
    children: list = None

    def __post_init__(self):
        if self.children is None:
            self.children = []


class FocusScriptParser:
    def __init__(self, tokens):
        self.tokens = list(tokens)
        self.tokens.append(Token("EOF", "EOF", -1, -1))
        self.pos = 0

    def current_token(self):
        return self.tokens[self.pos]

    def peek_token(self, offset=1):
        idx = self.pos + offset
        if idx < len(self.tokens):
            return self.tokens[idx]
        return Token("EOF", "EOF", -1, -1)

    def match(self, expected_type, expected_value=None):
        token = self.current_token()

        if token.type != expected_type:
            raise SyntaxError(
                f"Line {token.line}: Expected {expected_type}, got {token.type}"
            )

        if expected_value is not None and token.value != expected_value:
            raise SyntaxError(
                f"Line {token.line}: Expected '{expected_value}', got '{token.value}'"
            )

        self.pos += 1
        return token

    def skip_newlines(self):
        while self.current_token().type == "NEWLINE":
            self.pos += 1

    def parse_program(self):
        root = STNode(type="Program")
        self.skip_newlines()

        while self.current_token().type != "EOF":
            root.children.append(self.parse_statement())
            self.skip_newlines()

        return root

    def parse_statement(self):
        token = self.current_token()

        if token.type == "TYPE":
            return self.parse_declaration()

        elif token.type == "ID" and self.peek_token().type == "ASSIGN":
            return self.parse_assignment()

        elif token.type == "KEYWORD" and token.value == "ask":
            return self.parse_ask()

        elif token.type == "KEYWORD" and token.value == "ping":
            return self.parse_ping()

        elif token.type == "MOTIVATION":
            return self.parse_motivation()

        elif token.type == "KEYWORD" and token.value == "braincheck":
            return self.parse_braincheck()

        elif token.type == "KEYWORD" and token.value == "hyperfocus":
            return self.parse_hyperfocus()

        elif token.type == "KEYWORD" and token.value == "step":
            return self.parse_step()

        elif token.type == "KEYWORD" and token.value == "mission":
            return self.parse_mission()

        elif token.type == "KEYWORD" and token.value == "handback":
            return self.parse_handback()
        
        elif token.type == "KEYWORD" and token.value == "timer":
            return self.parse_timer()

        else:
            raise SyntaxError(
                f"Line {token.line}: Unexpected token {token.type} '{token.value}'"
            )

    def parse_block_until(self, stop_words):
        block = STNode(type="Block")
        self.skip_newlines()

        while not (
            self.current_token().type == "KEYWORD"
            and self.current_token().value in stop_words
        ):
            if self.current_token().type == "EOF":
                token = self.current_token()
                raise SyntaxError(
                    f"Line {token.line}: Expected one of {stop_words} before EOF"
                )

            block.children.append(self.parse_statement())
            self.skip_newlines()

        return block

    def parse_declaration(self):
        dtype = self.match("TYPE").value
        var_name = self.match("ID").value
        self.match("ASSIGN")
        expr = self.parse_expression()

        node = STNode(type="Declaration", value=var_name, dtype=dtype)
        node.children.append(expr)
        return node

    def parse_assignment(self):
        var_name = self.match("ID").value
        self.match("ASSIGN")
        expr = self.parse_expression()

        node = STNode(type="Assignment", value=var_name)
        node.children.append(expr)
        return node

    def parse_ask(self):
        self.match("KEYWORD", "ask")
        var_name = self.match("ID").value
        prompt_expr = self.parse_expression()

        node = STNode(type="AskInput", value=var_name)
        node.children.append(prompt_expr)
        return node

    def parse_ping(self):
        self.match("KEYWORD", "ping")
        node = STNode(type="OutputCommand", value="ping")
        node.children.append(self.parse_expression())
        return node

    def parse_motivation(self):
        self.match('MOTIVATION', 'colorping')
        node = STNode(type="Motivation", value="colorping")
        node.children.append(self.parse_expression())
        return node

    def parse_braincheck(self):
        self.match("KEYWORD", "braincheck")
        node = STNode(type="IfStatement")

        # condition
        node.children.append(self.parse_expression())

        # true block
        self.skip_newlines()
        true_block = self.parse_block_until({"backup", "end"})
        true_block.type = "TrueBlock"
        node.children.append(true_block)

        # optional backup block
        if self.current_token().type == "KEYWORD" and self.current_token().value == "backup":
            self.match("KEYWORD", "backup")
            self.skip_newlines()

            false_block = self.parse_block_until({"end"})
            false_block.type = "FalseBlock_Backup"
            node.children.append(false_block)

        self.match("KEYWORD", "end")
        return node

    def parse_hyperfocus(self):
        self.match("KEYWORD", "hyperfocus")
        node = STNode(type="WhileLoop")

        # condition
        node.children.append(self.parse_expression())

        # body
        self.skip_newlines()
        body = self.parse_block_until({"end"})
        body.type = "LoopBlock"
        node.children.append(body)

        self.match("KEYWORD", "end")
        return node

    def parse_step(self):
        self.match("KEYWORD", "step")
        loop_var = self.match("ID").value
        self.match("KEYWORD", "in")
        iterable = self.parse_expression()

        node = STNode(type="ForLoop", value=loop_var)
        node.children.append(iterable)

        self.skip_newlines()
        body = self.parse_block_until({"end"})
        body.type = "LoopBlock"
        node.children.append(body)

        self.match("KEYWORD", "end")
        return node

    def parse_mission(self):
        self.match("KEYWORD", "mission")
        func_name = self.match("ID").value
        self.match("LPAREN")

        params = STNode(type="Parameters")

        if self.current_token().type != "RPAREN":
            params.children.append(
                STNode(type="Parameter", value=self.match("ID").value)
            )

            while self.current_token().type == "COMMA":
                self.match("COMMA")
                params.children.append(
                    STNode(type="Parameter", value=self.match("ID").value)
                )

        self.match("RPAREN")

        node = STNode(type="FunctionDecl", value=func_name)
        node.children.append(params)

        self.skip_newlines()
        body = self.parse_block_until({"end"})
        body.type = "FunctionBlock"
        node.children.append(body)

        self.match("KEYWORD", "end")
        return node

    def parse_handback(self):
        self.match("KEYWORD", "handback")
        node = STNode(type="ReturnStatement")
        node.children.append(self.parse_expression())
        return node
    
    def parse_timer(self):
        self.match("KEYWORD", "timer")
        duration_node = self.parse_expression() # Expects a Number
        message_node = self.parse_expression()  # Expects a String

        node = STNode(type="TimerCommand")
        node.children.append(duration_node)
        node.children.append(message_node)
        return node

    # -----------------------------
    # Expressions
    # -----------------------------

    def parse_expression(self):
        return self.parse_comparison()

    def parse_comparison(self):
        node = self.parse_addition()

        while self.current_token().type in {"EQ", "NEQ", "LT", "GT", "LE", "GE"}:
            op = self.match(self.current_token().type).value
            right = self.parse_addition()

            new_node = STNode(type="BinaryOp", value=op)
            new_node.children = [node, right]
            node = new_node

        return node

    def parse_addition(self):
        node = self.parse_term()

        while self.current_token().type in {"PLUS", "MINUS"}:
            op = self.match(self.current_token().type).value
            right = self.parse_term()

            new_node = STNode(type="BinaryOp", value=op)
            new_node.children = [node, right]
            node = new_node

        return node

    def parse_term(self):
        node = self.parse_factor()

        while self.current_token().type in {"TIMES", "DIVIDE", "MODULO"}:
            op = self.match(self.current_token().type).value
            right = self.parse_factor()

            new_node = STNode(type="BinaryOp", value=op)
            new_node.children = [node, right]
            node = new_node

        return node

    def parse_factor(self):
        token = self.current_token()

        if token.type == "NUMBER":
            return STNode(type="Number", value=self.match("NUMBER").value)

        elif token.type == "STRING":
            return STNode(type="String", value=self.match("STRING").value)

        elif token.type == "BOOLEAN":
            return STNode(type="Boolean", value=self.match("BOOLEAN").value)

        elif token.type == "ID":
            if self.peek_token().type == "LPAREN":
                return self.parse_function_call()
            return STNode(type="Variable", value=self.match("ID").value)

        elif token.type == "LBRACKET":
            return self.parse_list_literal()

        elif token.type == "LPAREN":
            self.match("LPAREN")
            expr = self.parse_expression()
            self.match("RPAREN")
            return expr

        else:
            raise SyntaxError(
                f"Line {token.line}: Invalid expression starting with {token.type} '{token.value}'"
            )

    def parse_list_literal(self):
        self.match("LBRACKET")
        node = STNode(type="ListLiteral")

        if self.current_token().type != "RBRACKET":
            node.children.append(self.parse_expression())

            while self.current_token().type == "COMMA":
                self.match("COMMA")
                node.children.append(self.parse_expression())

        self.match("RBRACKET")
        return node

    def parse_function_call(self):
        func_name = self.match("ID").value
        self.match("LPAREN")

        node = STNode(type="FunctionCall", value=func_name)

        if self.current_token().type != "RPAREN":
            node.children.append(self.parse_expression())

            while self.current_token().type == "COMMA":
                self.match("COMMA")
                node.children.append(self.parse_expression())

        self.match("RPAREN")
        return node