#!/usr/bin/env python3
"""
Test the exact scenario from the screenshot to debug the issue
"""

from datetime import date
from models import SalaryInfo, DateInfo, ActiveDays
from salary_calculator import SalaryRetroCalculator

def test_screenshot_scenario():
    """Test exact inputs from screenshot"""
    print("=== TESTING EXACT SCREENSHOT SCENARIO ===")
    
    # Exact inputs from screenshot
    salary_info = SalaryInfo(
        old_monthly_rate=30000,    # From screenshot: P30,000
        new_monthly_rate=40000,    # From screenshot: P40,000  
        factor_rate=261
    )
    
    date_info = DateInfo(
        cutoff_start_date=date(2025, 7, 1),    # 07/01/2025
        cutoff_end_date=date(2025, 7, 15),     # 07/15/2025
        increase_start_date=date(2025, 6, 24)  # 06/24/2025 - BACKDATED
    )
    
    active_days = ActiveDays(
        sunday=False,    # Unchecked in screenshot
        monday=True,     # Checked in screenshot
        tuesday=True,    # Checked in screenshot
        wednesday=True,  # Checked in screenshot
        thursday=True,   # Checked in screenshot
        friday=True,     # Checked in screenshot
        saturday=False   # Unchecked in screenshot
    )
    
    print("INPUT VERIFICATION:")
    print(f"Old Rate: P{salary_info.old_monthly_rate:,.2f}")
    print(f"New Rate: P{salary_info.new_monthly_rate:,.2f}")
    print(f"Factor Rate: {salary_info.factor_rate}")
    print(f"Cutoff Period: {date_info.cutoff_start_date} to {date_info.cutoff_end_date}")
    print(f"Increase Date: {date_info.increase_start_date}")
    print(f"Active Days: {active_days.get_active_weekdays()}")
    print()
    
    # Test the calculation
    calculator = SalaryRetroCalculator(salary_info, date_info, active_days)
    
    print("CALCULATION CHECKS:")
    print(f"is_backdated(): {calculator.is_backdated()}")
    print(f"get_adjustment_type(): {calculator.get_adjustment_type()}")
    print()
    
    # Run the calculation - this will trigger our debug logs
    result = calculator.calculate_retro()
    
    print("\nRESULT VERIFICATION:")
    print(f"Step 1 Rate Difference: P{result.step1_rate_difference:,.2f}")
    print(f"Step 2 Daily Rate: P{result.step2_daily_rate_difference:.2f}")
    print(f"Step 3 Active Days: {result.step3_active_days_count}")
    print(f"Step 4 Final Amount: P{result.step4_final_adjustment:,.2f}")
    
    # Test the display formatting
    print("\nDISPLAY FORMATTING:")
    step3_format = result.format_step3()
    print(f"Title: {step3_format['title']}")
    print(f"Description: {step3_format['description']}")
    print(f"Calculation: {step3_format['calculation']}")
    
    print("\nEXPECTED vs ACTUAL:")
    print(f"Expected Days: 5 (June 24-30, Mon-Fri)")
    print(f"Actual Days: {result.step3_active_days_count}")
    print(f"Expected Description: 'Backdated period: 06/24/2025 to 06/30/2025'")
    print(f"Actual Description: '{step3_format['description']}'")
    
    if result.step3_active_days_count == 5 and "06/24/2025 to 06/30/2025" in step3_format['description']:
        print("✅ BUG FIXED!")
    else:
        print("❌ BUG STILL EXISTS!")

if __name__ == "__main__":
    test_screenshot_scenario()