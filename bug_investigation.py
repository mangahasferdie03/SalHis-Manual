#!/usr/bin/env python3
"""
Bug Investigation Script - Reproduce the screenshot issue
"""

from datetime import date, timedelta
from models import SalaryInfo, DateInfo, ActiveDays
from salary_calculator import SalaryRetroCalculator

def investigate_screenshot_bug():
    """Investigate the bug shown in the screenshot"""
    print("=== BUG INVESTIGATION: Screenshot Scenario ===")
    
    # From screenshot - we can see:
    # - Rate difference: ₱60,000 - ₱50,000 = ₱10,000
    # - Daily rate: ₱459.77 (suggests factor rate 261)
    # - Shows "From 7/1/2025 to 7/15/2025 = 11 days"
    # - Says "Backdated Increase" in header
    
    salary_info = SalaryInfo(
        old_monthly_rate=50000,
        new_monthly_rate=60000,
        factor_rate=261
    )
    
    # The bug: It shows cutoff period 7/1/2025 to 7/15/2025
    # But header says "Backdated Increase"
    # This means increase_start_date < cutoff_start_date, but display is wrong
    
    # Let's test different scenarios:
    
    print("\n--- SCENARIO 1: Increase date BEFORE cutoff (should be backdated) ---")
    date_info_1 = DateInfo(
        cutoff_start_date=date(2025, 7, 1),
        cutoff_end_date=date(2025, 7, 15),
        increase_start_date=date(2025, 6, 15)  # BEFORE cutoff - should be backdated
    )
    
    test_calculation(salary_info, date_info_1, "Backdated Test")
    
    print("\n--- SCENARIO 2: Increase date SAME as cutoff start (should be current) ---")
    date_info_2 = DateInfo(
        cutoff_start_date=date(2025, 7, 1),
        cutoff_end_date=date(2025, 7, 15),
        increase_start_date=date(2025, 7, 1)  # SAME as cutoff start
    )
    
    test_calculation(salary_info, date_info_2, "Same Date Test")
    
    print("\n--- SCENARIO 3: Check exact dates that produce 11 days ---")
    # From 7/1/2025 to 7/15/2025 (Mon-Fri) = 11 days
    # Let's verify this count
    date_info_3 = DateInfo(
        cutoff_start_date=date(2025, 7, 1),
        cutoff_end_date=date(2025, 7, 15),
        increase_start_date=date(2025, 7, 1)  # Same as cutoff to get cutoff period count
    )
    
    test_calculation(salary_info, date_info_3, "11 Days Verification")


def test_calculation(salary_info, date_info, test_name):
    """Test a specific calculation scenario"""
    active_days = ActiveDays(
        sunday=False,
        monday=True,
        tuesday=True,
        wednesday=True,
        thursday=True,
        friday=True,
        saturday=False
    )
    
    calculator = SalaryRetroCalculator(salary_info, date_info, active_days)
    
    print(f"\n{test_name}:")
    print(f"  Increase Date: {date_info.increase_start_date}")
    print(f"  Cutoff Start:  {date_info.cutoff_start_date}")
    print(f"  Cutoff End:    {date_info.cutoff_end_date}")
    print(f"  Is Backdated:  {calculator.is_backdated()}")
    print(f"  Adjustment Type: {calculator.get_adjustment_type()}")
    
    result = calculator.calculate_retro()
    step3_format = result.format_step3()
    
    print(f"  Step 3 Description: {step3_format['description']}")
    print(f"  Step 3 Calculation: {step3_format['calculation']}")
    print(f"  Active Days Count: {result.step3_active_days_count}")


if __name__ == "__main__":
    investigate_screenshot_bug()