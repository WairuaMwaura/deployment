#
# Sample calculator class.
class Calculator:
    #
    # This is a method does the actual math.
    # Static method - no need for referencing self/this since it doesn't access
    #   any properties or methods of the same class/object .
    @staticmethod
    def sum(a, b):
        return a + b