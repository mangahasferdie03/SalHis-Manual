#!/usr/bin/env python3
"""
Try to reproduce the EXACT bug from the screenshot
"""

from datetime import date
from models import SalaryInfo, DateInfo, ActiveDays
from salary_calculator import SalaryRetroCalculator

def test_exact_screenshot_values():
    """Try to reproduce the exact values from the screenshot"""
    print("=== REPRODUCING EXACT SCREENSHOT VALUES ===")
    
    # From screenshot we can extract:
    # Old Rate: ₱50,000.00
    # New Rate: ₱60,000.00  
    # Rate Difference: ₱10,000.00
    # Daily Rate Difference: ₱459.77
    # Factor Rate: (10,000 × 12) ÷ 459.77 = 261 (approximately)
    # Final Amount: 11 × ₱459.77 = ₱5,057.47
    
    salary_info = SalaryInfo(
        old_monthly_rate=50000,
        new_monthly_rate=60000,
        factor_rate=261
    )
    
    # The key question: What increase date would cause:
    # 1. Header to show "Backdated Increase"
    # 2. BUT Step 3 to show "From 7/1/2025 to 7/15/2025"
    # 3. AND count 11 days
    
    print("Testing various increase dates to find the bug pattern...")
    
    test_dates = [
        ("2025-06-30", "Day before cutoff"),
        ("2025-07-01", "Same as cutoff start"),  
        ("2025-07-02", "Day after cutoff start"),
        ("2025-06-15", "Well before cutoff"),
        ("2025-05-15", "Much earlier"),
    ]
    
    cutoff_start = date(2025, 7, 1)
    cutoff_end = date(2025, 7, 15)
    
    for date_str, description in test_dates:
        year, month, day = map(int, date_str.split('-'))
        increase_date = date(year, month, day)
        
        date_info = DateInfo(
            cutoff_start_date=cutoff_start,
            cutoff_end_date=cutoff_end,
            increase_start_date=increase_date
        )
        
        active_days = ActiveDays(
            sunday=False, monday=True, tuesday=True, 
            wednesday=True, thursday=True, friday=True, saturday=False
        )
        
        calculator = SalaryRetroCalculator(salary_info, date_info, active_days)
        result = calculator.calculate_retro()
        step3 = result.format_step3()
        
        print(f"\nIncrease Date: {date_str} ({description})")
        print(f"  Is Backdated: {calculator.is_backdated()}")
        print(f"  Adjustment Type: {calculator.get_adjustment_type()}")
        print(f"  Step 3 Description: {step3['description']}")
        print(f"  Active Days: {result.step3_active_days_count}")
        print(f"  Final Amount: P{result.step4_final_adjustment:,.2f}")
        
        # Check if this matches screenshot exactly
        if (calculator.get_adjustment_type() == "Backdated Increase" and 
            "7/1/2025 to 7/15/2025" in step3['description'] and
            result.step3_active_days_count == 11):
            print("  *** FOUND EXACT MATCH FOR SCREENSHOT BUG! ***")

if __name__ == "__main__":
    test_exact_screenshot_values()