#!/usr/bin/env python3
"""
Debug script to test and verify backdated increase calculations
"""

from datetime import date, timedelta
from models import SalaryInfo, DateInfo, ActiveDays
from salary_calculator import SalaryRetroCalculator

def debug_backdated_calculation():
    """Test backdated calculation with detailed debug output"""
    print("=== DEBUG: Backdated Increase Calculation ===")
    
    # Test case: June 15 increase, July 1-15 cutoff
    salary_info = SalaryInfo(
        old_monthly_rate=30000,
        new_monthly_rate=40000,
        factor_rate=261
    )
    
    date_info = DateInfo(
        cutoff_start_date=date(2024, 7, 1),
        cutoff_end_date=date(2024, 7, 15),
        increase_start_date=date(2024, 6, 15)  # Backdated
    )
    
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
    
    print(f"Increase Start Date: {date_info.increase_start_date}")
    print(f"Cutoff Start Date: {date_info.cutoff_start_date}")
    print(f"Cutoff End Date: {date_info.cutoff_end_date}")
    print(f"Is Backdated: {calculator.is_backdated()}")
    print()
    
    # Manual calculation to verify
    if calculator.is_backdated():
        adjustment_start = date_info.increase_start_date
        adjustment_end = date_info.cutoff_start_date - timedelta(days=1)
        print(f"Expected Adjustment Period: {adjustment_start} to {adjustment_end}")
        
        # Count days manually
        active_weekdays = active_days.get_active_weekdays()
        print(f"Active Weekdays: {active_weekdays}")
        
        manual_count = 0
        current_date = adjustment_start
        print("\nDay-by-day breakdown:")
        while current_date <= adjustment_end:
            weekday = current_date.weekday()
            is_active = weekday in active_weekdays
            if is_active:
                manual_count += 1
            print(f"  {current_date} ({current_date.strftime('%A')}): {'Active' if is_active else 'Inactive'}")
            current_date += timedelta(days=1)
        
        print(f"\nManual Count: {manual_count} active days")
    
    # Run actual calculation
    result = calculator.calculate_retro()
    
    print(f"\nCalculator Result:")
    print(f"Step 3 Active Days: {result.step3_active_days_count}")
    print(f"Final Adjustment: P{result.step4_final_adjustment:,.2f}")
    
    # Test format_step3 display
    step3_format = result.format_step3()
    print(f"\nStep 3 Display:")
    print(f"Title: {step3_format['title']}")
    print(f"Description: {step3_format['description']}")
    print(f"Calculation: {step3_format['calculation']}")

def test_current_period_calculation():
    """Test current period calculation for comparison"""
    print("\n\n=== DEBUG: Current Period Calculation (for comparison) ===")
    
    salary_info = SalaryInfo(
        old_monthly_rate=30000,
        new_monthly_rate=40000,
        factor_rate=261
    )
    
    date_info = DateInfo(
        cutoff_start_date=date(2024, 7, 1),
        cutoff_end_date=date(2024, 7, 15),
        increase_start_date=date(2024, 7, 7)  # Current period
    )
    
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
    result = calculator.calculate_retro()
    
    print(f"Current Period Active Days: {result.step3_active_days_count}")
    print(f"Current Period Adjustment: P{result.step4_final_adjustment:,.2f}")
    
    step3_format = result.format_step3()
    print(f"Current Period Description: {step3_format['description']}")

if __name__ == "__main__":
    debug_backdated_calculation()
    test_current_period_calculation()