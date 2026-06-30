class SysArgNotFoundError(Exception):
    def __init__(self, arg_pos=None):
        self.arg_pos = arg_pos

    def __str__(self):
        if self.arg_pos:
            return f'expected at least {self.arg_pos} command line argument{"s" if self.arg_pos > 1 else ""}'
        else:
            return "command line argument not found"