import warnings

from ..expr import Expr


class PrinterBase:

    force_cast_arguments = False
    constant_target = None

    def __init__(self, need_ref, debug=1):
        self.need_ref = need_ref
        self.defined_refs = set()
        self.assignments = []
        if self.constant_target is not None:
            self.constant_printer = self.constant_target.Printer(need_ref, debug=debug)
            self.constant_printer.assignments = self.assignments
            self.constant_printer.defined_refs = self.defined_refs
        else:
            self.constant_printer = self
        self.debug = debug

    def get_type(self, expr):
        typ = expr.get_type()
        if typ.kind == "type":
            typ = str(typ.param)
        else:
            typ = str(typ)
            typ = self.type_to_target[typ]
        return typ

    def make_assignment(self, typ, var, value):
        raise NotImplementedError(type(self))

    def make_constant(self, like, value):
        raise NotImplementedError(type(self))

    def make_apply(self, expr, name, tab=""):
        raise NotImplementedError(type(self))

    def show_value(self, var):
        return NotImplemented

    def check_dtype(self, var, dtype):
        return NotImplemented

    def tostring(self, expr, tab=''):
        """TODO: Implement this function"""
        if isinstance(expr, Expr):
            if self.need_ref and expr in self.defined_refs:
                # Expression already has a reference, return the variable name
                return f"var_{id(expr)}"
            elif self.need_ref and expr.is_complex():
                # Complex expression that needs a reference
                var_name = f"var_{id(expr)}"
                if expr not in self.defined_refs:
                    # Create assignment for this expression
                    expr_type = self.get_type(expr)
                    expr_value = self._expr_to_string(expr, tab)
                    assignment = self.make_assignment(expr_type, var_name, expr_value)
                    self.assignments.append(tab + assignment)
                    self.defined_refs.add(expr)
                return var_name
            else:
                # Simple expression, convert directly
                return self._expr_to_string(expr, tab)
        else:
            # Not an expression, return string representation
            return str(expr)

    def _expr_to_string(self, expr, tab):
        """Helper method to convert expression to string"""
        if hasattr(expr, 'op'):
            if expr.op == 'apply':
                return self.make_apply(expr, expr.name, tab)
            elif expr.op == 'constant':
                return self.make_constant(expr, expr.value)
        # Fallback to string representation
        return str(expr)
