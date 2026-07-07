# transpiler.py

class FocusScriptTranspiler:
    def __init__(self, ast):
        self.ast = ast
        self.indent_level = 0

    def get_indent(self):
        return "    " * self.indent_level

    def transpile(self, node=None):
        if node is None:
            node = self.ast

        if node.type == "Program":
            code = ""
            for child in node.children:
                code += self.transpile(child) + "\n"
            return code

        elif node.type == "Declaration":
            # في بايثون لا نحتاج لكلمة whole أو text، نكتب اسم المتغير مباشرة
            val = self.transpile(node.children[0])
            return f"{self.get_indent()}{node.value} = {val}"

        elif node.type == "Assignment":
            val = self.transpile(node.children[0])
            return f"{self.get_indent()}{node.value} = {val}"

        elif node.type == "OutputCommand": # ping
            val = self.transpile(node.children[0])
            return f"{self.get_indent()}print({val})"

        elif node.type == "AskInput": # ask
            prompt = self.transpile(node.children[0])
            return f"{self.get_indent()}{node.value} = get_input({prompt})"

        elif node.type == "IfStatement":
            cond = self.transpile(node.children[0])
            code = f"{self.get_indent()}if {cond}:\n"
            
            self.indent_level += 1
            code += self.transpile(node.children[1]) # TrueBlock
            self.indent_level -= 1

            if len(node.children) > 2: # Backup (Else)
                code += f"{self.get_indent()}else:\n"
                self.indent_level += 1
                code += self.transpile(node.children[2])
                self.indent_level -= 1
            return code

        elif node.type in ["TrueBlock", "FalseBlock_Backup", "LoopBlock", "FunctionBlock", "Block"]:
            block_code = ""
            if not node.children:
                block_code += f"{self.get_indent()}pass\n"
            for child in node.children:
                block_code += self.transpile(child) + "\n"
            return block_code

        elif node.type == "WhileLoop":
            cond = self.transpile(node.children[0])
            # Inject the safety counter!
            code = f"{self.get_indent()}_safe_counter = 0\n"
            code += f"{self.get_indent()}while {cond}:\n"
    
            self.indent_level += 1
            # Add the safety check and the rest of the user's code
            safety_check = f"{self.get_indent()}_safe_counter += 1\n"
            safety_check += f"{self.get_indent()}if _safe_counter > 10000:\n"
            safety_check += f"{self.get_indent()}    print('💛 FocusScript safely paused your \\'hyperfocus\\' loop!')\n"
            safety_check += f"{self.get_indent()}    break\n"
    
            code += safety_check
            code += self.transpile(node.children[1]) # The user's original loop body
            self.indent_level -= 1
            return code


        elif node.type == "ForLoop":
            # step x in list
            iterable = self.transpile(node.children[0])
            code = f"{self.get_indent()}for {node.value} in {iterable}:\n"
            self.indent_level += 1
            code += self.transpile(node.children[1])
            self.indent_level -= 1
            return code

        elif node.type == "FunctionDecl":
            params = ", ".join([p.value for p in node.children[0].children])
            code = f"{self.get_indent()}def {node.value}({params}):\n"
            self.indent_level += 1
            code += self.transpile(node.children[1])
            self.indent_level -= 1
            return code

        elif node.type == "ReturnStatement":
            val = self.transpile(node.children[0])
            return f"{self.get_indent()}return {val}"

        elif node.type == "BinaryOp":
            left = self.transpile(node.children[0])
            right = self.transpile(node.children[1])
            return f"({left} {node.value} {right})"

        elif node.type == "Number":
            return node.value

        elif node.type == "String":
            return node.value

        elif node.type == "Boolean":
            return "True" if node.value == "on" else "False"

        elif node.type == "Variable":
            return node.value

        elif node.type == "ListLiteral":
            elements = [self.transpile(c) for c in node.children]
            return "[" + ", ".join(elements) + "]"

        elif node.type == "FunctionCall":
            args = [self.transpile(c) for c in node.children]
            return f"{node.value}({', '.join(args)})"

        elif node.type == "Motivation":
            if node.value == "colorping":
                val = self.transpile(node.children[0])
                # Secret prefix so the GUI knows to color it!
                return f"{self.get_indent()}print('✨COLORPING✨' + str({val}))"
        
        elif node.type == "TimerCommand":
            duration = self.transpile(node.children[0])
            message = self.transpile(node.children[1])
        # This will generate a line like: start_timer(20, "Time for a break!")
            return f"{self.get_indent()}start_timer({duration}, {message})"
        return ""

