import math
from decimal import Decimal, getcontext

def greeting():
    print("Saudações Vascaínas!")


def calculate_pi(digits=5):
    """
    Calculate pi to the specified number of decimal digits using the Bailey–Borwein–Plouffe formula.
    
    Args:
        digits (int): The number of decimal digits to calculate (default is 5)
    
    Returns:
        float: Pi calculated to the specified number of decimal places
    """
    # Set precision higher than needed to ensure accuracy
    getcontext().precision = digits + 10
    
    # Using Machin's formula: pi/4 = 4*arctan(1/5) - arctan(1/239)
    # This converges quickly and is accurate
    pi = compute_pi_machin(digits + 10)
    
    # Round to the desired number of decimal digits
    rounded_pi = round(pi, digits)
    return rounded_pi


def compute_pi_machin(precision):
    """
    Compute pi using Machin's formula: pi = 16*arctan(1/5) - 4*arctan(1/239)
    
    Args:
        precision (int): The precision level for computation
    
    Returns:
        Decimal: Pi computed to the specified precision
    """
    getcontext().precision = precision
    
    one = Decimal(1)
    # Machin's formula: pi = 16*arctan(1/5) - 4*arctan(1/239)
    pi = 4 * (4 * arctan_decimal(one / 5) - arctan_decimal(one / 239))
    return pi


def arctan_decimal(x):
    """
    Calculate arctangent using Taylor series expansion.
    
    Args:
        x (Decimal): Input value
    
    Returns:
        Decimal: Arctangent of x
    """
    getcontext().precision = getcontext().precision + 5
    
    power = x
    result = power
    i = 1
    
    while True:
        power *= -x * x
        term = power / (2 * i + 1)
        
        if abs(term) < Decimal(10) ** -(getcontext().precision - 5):
            break
        
        result += term
        i += 1
    
    return result