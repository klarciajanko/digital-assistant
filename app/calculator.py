import ast
import operator
import math
OPS={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Div:operator.truediv,ast.Mod:operator.mod,ast.Pow:operator.pow}
def calculate(expression):
    if len(expression)>200: raise ValueError('Expression is too long.')
    tree=ast.parse(expression.replace('×','*').replace('÷','/').replace('^','**'),mode='eval')
    def visit(n):
        if isinstance(n,ast.Constant) and type(n.value) in (int,float): v=n.value
        elif isinstance(n,ast.UnaryOp) and type(n.op) in (ast.UAdd,ast.USub): v=visit(n.operand)*(1 if isinstance(n.op,ast.UAdd) else -1)
        elif isinstance(n,ast.BinOp) and type(n.op) in OPS:
            a,b=visit(n.left),visit(n.right)
            if isinstance(n.op,ast.Pow) and abs(b)>100: raise ValueError('Exponent too large.')
            v=OPS[type(n.op)](a,b)
        else: raise ValueError('Use numbers, arithmetic operators and parentheses only.')
        if type(v) not in (int,float) or abs(v)>1e100 or not math.isfinite(v): raise ValueError('Result out of range.')
        return v
    return visit(tree.body)
