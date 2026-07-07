# 🚀 FocusScript Interpreter (Scanner + Parser + Semantic Analyzer)

A simple educational interpreter for a custom programming language called **FocusScript**.

This project demonstrates the basic stages of building a programming language:

- Lexical Analysis (Scanner)
- Syntax Analysis (Parser)
- Semantic Analysis

---

## 📌 Project Overview

FocusScript is a beginner-friendly mini programming language with simple, readable syntax.

The project processes code in 3 main stages:

1. **Scanner / Tokenizer**  
   Converts raw code into tokens.

2. **Parser**  
   Converts tokens into an Abstract Syntax Tree (AST).

3. **Semantic Analyzer**  
   Checks meaning, types, scopes, and undeclared variables.

The `main.py` file runs the full process and prints the tokens, AST, and semantic analysis results.

---

## 🧠 Language Features

### ✅ Data Types

| Type | Meaning |
|---|---|
| `whole` | Integer numbers |
| `decimal` | Decimal numbers |
| `text` | Strings |
| `onoff` | Boolean values |
| `ordered_stash` | Lists |

---

## ✅ Supported Syntax

### Variable Declaration

```txt
whole counter = 0
text name = "Maya"
decimal height = 1.65
onoff is_ready = on
```

---

### Output

```txt
ping "Hello World"
```

---

### Input

```txt
ask name "Enter your name:"
```

---

### If Statement

```txt
braincheck age == "20"
    ping "You are 20"
backup
    ping "You are not 20"
end
```

---

### While Loop

```txt
whole counter = 0

hyperfocus counter < 5
    ping "Counting..."
    counter = counter + 1
end
```

---

### For Loop

```txt
ordered_stash tasks = ["email", "study", "exercise"]

step task in tasks
    ping task
end
```

---

### Function Declaration

```txt
mission add(a, b)
    handback a + b
end
```

---

## 🏗️ Project Structure

```txt
project/
│
├── scanner.py
├── parser.py
├── semanticAnalyser.py
├── main.py
└── README.md
```

### File Descriptions

| File | Description |
|---|---|
| `scanner.py` | Converts source code into tokens |
| `parser.py` | Builds the Abstract Syntax Tree |
| `semanticAnalyser.py` | Performs semantic checks |
| `main.py` | Runs the scanner, parser, and semantic analyzer |

---

## ⚙️ How the Project Works

### 1. Scanner

The scanner reads the source code and converts it into tokens.

Example:

```txt
ping "Hello"
```

Becomes tokens like:

```txt
KEYWORD: ping
STRING: "Hello"
```

---

### 2. Parser

The parser receives tokens from the scanner and builds an AST.

The AST represents the structure of the program in a tree format.

---

### 3. Semantic Analyzer

The semantic analyzer checks if the code makes sense.

It checks:

- Variables are declared before use
- Variables are not redeclared in the same scope
- Type mismatch errors
- Invalid operations
- Conditions are boolean type
- Loops use correct conditions

---

## ▶️ How to Run

### 1. Open the project folder

```bash
cd project-folder
```

### 2. Run the main file

```bash
python main.py
```

or:

```bash
python3 main.py
```

---

## 🖥️ Expected Output

When you run the project, it will print:

1. The generated tokens
2. The parsed AST
3. Semantic analysis messages

Example output sections:

```txt
========== TOKENS ==========

========== PARSING ==========

========== SEMANTIC ANALYSIS ==========
```

---

## 🎯 Learning Goals

This project helps understand:

- How programming languages are built
- How scanners/tokenizers work
- How parsers create syntax trees
- How semantic analyzers detect errors
- Basic compiler design concepts

---

## 🔥 Future Improvements

Possible future updates:

- Add a real interpreter to execute the code
- Improve error messages
- Add more built-in functions
- Add support for function calls in semantic analysis
- Add file input instead of hardcoded sample code
- Create a GUI or web interface

---

## 👩‍💻 Author

This project was created for learning compiler design concepts using Python.

---

## 📌 Notes

This is an educational project and is mainly intended to demonstrate how scanners, parsers, and semantic analyzers work together.
