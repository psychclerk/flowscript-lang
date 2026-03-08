#!/usr/bin/env python3
"""
LB2Python - Liberty BASIC to Python Transpiler
Command-line interface
"""

import argparse
import sys
from pathlib import Path
from typing import Optional

from .parser import LBParser, ParseError as LBParseError
from .transformer import LBToASTTransformer
from .codegen import PythonCodeGenerator


class TranspilerError(Exception):
    """Base exception for transpiler errors"""
    pass


class ParseError(TranspilerError):
    """Parse error with location information"""
    def __init__(self, message: str, filename: str = '<string>',
                 lineno: int = 0, col_offset: int = 0):
        self.message = message
        self.filename = filename
        self.lineno = lineno
        self.col_offset = col_offset
        super().__init__(self.format_message())
    
    def format_message(self) -> str:
        location = f"{self.filename}:{self.lineno}:{self.col_offset}"
        return f"Parse error at {location}: {self.message}"


class Transpiler:
    """Main transpiler class"""
    
    def __init__(self, debug: bool = False, optimize: bool = True):
        self.debug = debug
        self.optimize = optimize
        self.parser = LBParser(debug=debug)
        self.transformer = LBToASTTransformer()
    
    def transpile(self, source: str, filename: str = '<string>') -> str:
        """
        Transpile Liberty BASIC source to Python
        
        Args:
            source: LB source code
            filename: Source filename for error reporting
            
        Returns:
            Generated Python code
        """
        try:
            # Parse source
            parse_tree = self.parser.parse(source, filename)
            
            if self.debug:
                print(f"Parse tree:\n{parse_tree.pretty()}\n", file=sys.stderr)
        
        except LBParseError as e:
            raise ParseError(e.message, e.filename, e.lineno, e.col_offset) from e
        
        # Transform to AST
        ast = self.transformer.transform(parse_tree)
        
        if self.debug:
            print(f"AST: {ast}\n", file=sys.stderr)
        
        # Generate Python code
        generator = PythonCodeGenerator(runtime_imports=True)
        python_code = generator.generate(ast)
        
        return python_code
    
    def transpile_file(self, input_path: Path, output_path: Optional[Path] = None) -> str:
        """
        Transpile a .bas file
        
        Args:
            input_path: Path to LB source file
            output_path: Path to write Python output (if None, returns code)
            
        Returns:
            Generated Python code
        """
        if not input_path.exists():
            raise FileNotFoundError(f"Input file not found: {input_path}")
        
        # Read source
        encodings = ['utf-8', 'latin-1', 'cp1252']
        source = None
        
        for encoding in encodings:
            try:
                with open(input_path, 'r', encoding=encoding) as f:
                    source = f.read()
                break
            except UnicodeDecodeError:
                continue
        
        if source is None:
            raise TranspilerError(f"Could not decode file with any supported encoding: {input_path}")
        
        # Transpile
        python_code = self.transpile(source, str(input_path))
        
        # Write output if path specified
        if output_path:
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(python_code)
        
        return python_code


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description='Transpile Liberty BASIC v4 code to Python',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s program.bas                    # Output to stdout
  %(prog)s program.bas -o program.py      # Write to file
  %(prog)s program.bas --no-optimize      # Disable optimizations
  %(prog)s program.bas --debug            # Enable debug output
        """
    )
    
    parser.add_argument(
        'input',
        type=Path,
        help='Input Liberty BASIC file (.bas)'
    )
    
    parser.add_argument(
        '-o', '--output',
        type=Path,
        help='Output Python file (default: stdout)'
    )
    
    parser.add_argument(
        '--no-optimize',
        action='store_true',
        help='Disable code optimizations'
    )
    
    parser.add_argument(
        '--debug',
        action='store_true',
        help='Enable debug output and verbose error messages'
    )
    
    parser.add_argument(
        '--version',
        action='version',
        version='%(prog)s 1.0.0'
    )
    
    args = parser.parse_args()
    
    try:
        # Create transpiler
        transpiler = Transpiler(
            debug=args.debug,
            optimize=not args.no_optimize
        )
        
        # Transpile file
        python_code = transpiler.transpile_file(
            args.input,
            args.output
        )
        
        # Output
        if args.output:
            print(f"Successfully transpiled {args.input} -> {args.output}")
        else:
            print(python_code)
        
        return 0
    
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    
    except ParseError as e:
        print(f"{e}", file=sys.stderr)
        return 2
    
    except Exception as e:
        if args.debug:
            import traceback
            traceback.print_exc()
        else:
            print(f"Error: {e}", file=sys.stderr)
        return 3


if __name__ == '__main__':
    sys.exit(main())
