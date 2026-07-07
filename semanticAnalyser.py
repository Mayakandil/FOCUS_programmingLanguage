class IdentifierInfo:
    def __init__(self, name, dtype):
        self.name = name
        self.dtype = dtype


class SymbolTable:
    def __init__(self):
        self.scopes = [{}]

    def push_scope(self):
        self.scopes.append({})

    def pop_scope(self):
        if len(self.scopes) > 1:
            self.scopes.pop()
        else:
            print("Semantic Warning: Attempt to pop global scope ignored.")

    def declare(self, name, dtype):
        current_scope = self.scopes[-1]

        # redeclaration check in current scope
        if name in current_scope:
            print(f"Semantic Error: Redeclaration of '{name}' in the same scope.")
            return None

        current_scope[name] = IdentifierInfo(name, dtype)
        return current_scope[name]

    def lookup(self, name):
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        return None


class FocusScriptSemanticAnalyzer:
    def __init__(self, ast_root):
        self.ast_root = ast_root
        self.sym_table = SymbolTable()

    def check_type(self, expected_type, actual_type, operator="="):
        if expected_type == "unknown" or actual_type == "unknown":
            return False

        if expected_type != actual_type:
            print(
                f"Semantic Error: Type mismatch. Cannot do '{expected_type} {operator} {actual_type}'."
            )
            return False
        return True

    def get_identifier_type(self, name):
        info = self.sym_table.lookup(name)
        if info is None:
            print(f"Semantic Error: Undeclared identifier '{name}'.")
            return "unknown"
        return info.dtype

    def check_binary_operation(self, left_type, op, right_type):
        # arithmetic operators
        if op in {"+", "-", "*", "/", "%"}:
            # numeric operations
            if left_type in {"whole", "decimal"} and right_type in {"whole", "decimal"}:
                if left_type == "decimal" or right_type == "decimal":
                    return "decimal"
                return "whole"

            # text concatenation
            if op == "+" and left_type == "text" and right_type == "text":
                return "text"

            print(f"Semantic Error: Invalid operation '{left_type} {op} {right_type}'.")
            return "unknown"

        # equality operators
        if op in {"==", "!="}:
            if left_type == right_type:
                return "onoff"

            print(f"Semantic Error: Cannot compare '{left_type}' with '{right_type}' using '{op}'.")
            return "unknown"

        # relational operators
        if op in {"<", ">", "<=", ">="}:
            if left_type in {"whole", "decimal"} and right_type in {"whole", "decimal"}:
                return "onoff"

            print(f"Semantic Error: Invalid comparison '{left_type} {op} {right_type}'.")
            return "unknown"

        print(f"Semantic Error: Unknown operator '{op}'.")
        return "unknown"

    def analyze(self):
        print("\n--- SEMANTIC ANALYSIS START ---")
        self.visit(self.ast_root)
        print("--- SEMANTIC ANALYSIS FINISHED ---\n")

    def visit(self, node):
        if node is None:
            return "unknown"

        if node.type == "Program":
            for child in node.children:
                self.visit(child)

        elif node.type == "Declaration":
            var_name = node.value
            var_type = node.dtype

            # check redeclaration in current scope
            declared = self.sym_table.declare(var_name, var_type)

            expr_type = self.visit(node.children[0])

            if declared is not None:
                self.check_type(var_type, expr_type, "=")

        elif node.type == "Assignment":
            var_info = self.sym_table.lookup(node.value)
            if var_info is None:
                print(f"Semantic Error: Assignment to undeclared variable '{node.value}'.")
                return "unknown"

            expr_type = self.visit(node.children[0])
            self.check_type(var_info.dtype, expr_type, "=")

        elif node.type == "IfStatement":
            condition_type = self.visit(node.children[0])

            if condition_type != "onoff":
                print("Semantic Error: braincheck condition must be of type 'onoff'.")

            self.sym_table.push_scope()
            self.visit(node.children[1])   # TrueBlock
            self.sym_table.pop_scope()

            if len(node.children) > 2:
                self.sym_table.push_scope()
                self.visit(node.children[2])   # FalseBlock_Backup
                self.sym_table.pop_scope()

        elif node.type == "WhileLoop":
            condition_type = self.visit(node.children[0])

            if condition_type != "onoff":
                print("Semantic Error: hyperfocus condition must be of type 'onoff'.")

            self.sym_table.push_scope()
            self.visit(node.children[1])
            self.sym_table.pop_scope()

        elif node.type == "ForLoop":
            iterable_type = self.visit(node.children[0])

            if iterable_type != "ordered_stash":
                print("Semantic Error: step loop expects an 'ordered_stash'.")

            self.sym_table.push_scope()
            self.sym_table.declare(node.value, "unknown")  # loop variable
            self.visit(node.children[1])
            self.sym_table.pop_scope()

        elif node.type in ["TrueBlock", "FalseBlock_Backup", "LoopBlock", "OutputCommand", "Motivation","TimerCommand"]:
            for child in node.children:
                self.visit(child)

        elif node.type == "BinaryOp":
            left_type = self.visit(node.children[0])
            right_type = self.visit(node.children[1])
            return self.check_binary_operation(left_type, node.value, right_type)

        elif node.type == "Number":
            if "." in node.value:
                return "decimal"
            return "whole"

        elif node.type == "String":
            return "text"

        elif node.type == "Boolean":
            return "onoff"

        elif node.type == "Variable":
            return self.get_identifier_type(node.value)

        elif node.type == "ListLiteral":
            for child in node.children:
                self.visit(child)
            return "ordered_stash"
        
        elif node.type == "AskInput":
            var_info = self.sym_table.lookup(node.value)
            if var_info is None:
                # ADHD Friendly Feature: Auto-declare input variables as 'text'!
                self.sym_table.declare(node.value, "text")
                
            self.visit(node.children[0]) # Visit the prompt string

        return "unknown"