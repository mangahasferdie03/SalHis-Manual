from datetime import date, timedelta
from models import SalaryInfo, DateInfo, ActiveDays, CalculationResult


class SalaryRetroCalculator:
    """
    Calculator for salary retro computation supporting future-dated and backdated increases
    """
    
    def __init__(self, salary_info: SalaryInfo, date_info: DateInfo, active_days: ActiveDays):
        self.salary_info = salary_info
        self.date_info = date_info
        self.active_days = active_days
    
    def calculate_retro(self) -> CalculationResult:
        """
        Main calculation method that performs the 4-step retro computation
        """
        # Step 1: Calculate rate difference
        step1_rate_difference = self._calculate_rate_difference()
        
        # Step 2: Calculate daily rate difference
        step2_daily_rate_difference = self._calculate_daily_rate_difference(step1_rate_difference)
        
        # Step 3: Count active days in the adjustment period
        step3_active_days_count = self._count_active_days()
        
        # Step 4: Calculate final adjustment amount
        step4_final_adjustment = self._calculate_final_adjustment(
            step2_daily_rate_difference, 
            step3_active_days_count
        )
        
        return CalculationResult(
            step1_rate_difference=step1_rate_difference,
            step2_daily_rate_difference=step2_daily_rate_difference,
            step3_active_days_count=step3_active_days_count,
            step4_final_adjustment=step4_final_adjustment,
            salary_info=self.salary_info,
            date_info=self.date_info,
            active_days=self.active_days
        )
    
    def _calculate_rate_difference(self) -> float:
        """Step 1: New Rate - Old Rate"""
        return self.salary_info.new_monthly_rate - self.salary_info.old_monthly_rate
    
    def _calculate_daily_rate_difference(self, rate_difference: float) -> float:
        """Step 2: (Rate Difference × 12) ÷ Factor Rate"""
        return (rate_difference * 12) / self.salary_info.factor_rate
    
    def _count_active_days(self) -> int:
        """
        Step 3: Count active working days in the adjustment period
        
        For backdated increases: Count from increase_start_date to (cutoff_start_date - 1)
        For current/future increases: Count within the cutoff period overlap
        """
        print(f"=== _count_active_days() CALLED ===")
        print(f"Increase Date: {self.date_info.increase_start_date}")
        print(f"Cutoff Start: {self.date_info.cutoff_start_date}")
        print(f"Cutoff End: {self.date_info.cutoff_end_date}")
        print(f"is_backdated(): {self.is_backdated()}")
        
        if self.is_backdated():
            # For backdated increases: count from backdated date to day before cutoff starts
            adjustment_start = self.date_info.increase_start_date
            adjustment_end = self.date_info.cutoff_start_date - timedelta(days=1)
            print(f"BACKDATED PATH: {adjustment_start} to {adjustment_end}")
        else:
            # For current/future increases: count overlap with cutoff period
            adjustment_start = max(self.date_info.increase_start_date, self.date_info.cutoff_start_date)
            adjustment_end = self.date_info.cutoff_end_date
            print(f"CURRENT/FUTURE PATH: {adjustment_start} to {adjustment_end}")
        
        # If adjustment period is invalid, no adjustment needed
        if adjustment_start > adjustment_end:
            print(f"INVALID PERIOD - returning 0")
            return 0
        
        # Count active days in the adjustment period
        active_weekdays = self.active_days.get_active_weekdays()
        active_days_count = 0
        
        current_date = adjustment_start
        while current_date <= adjustment_end:
            # Check if current date's weekday is in active days
            if current_date.weekday() in active_weekdays:
                active_days_count += 1
            current_date += timedelta(days=1)
        
        print(f"FINAL RESULT: {active_days_count} active days")
        print(f"=== _count_active_days() END ===")
        return active_days_count
    
    def _calculate_final_adjustment(self, daily_rate_difference: float, active_days_count: int) -> float:
        """Step 4: Active Days × Daily Rate Difference"""
        return daily_rate_difference * active_days_count
    
    def is_future_dated(self) -> bool:
        """Check if the increase is future-dated"""
        return self.date_info.increase_start_date > self.date_info.cutoff_end_date
    
    def is_backdated(self) -> bool:
        """Check if the increase is backdated"""
        return self.date_info.increase_start_date < self.date_info.cutoff_start_date
    
    def is_current_period(self) -> bool:
        """Check if the increase is within the current cutoff period"""
        return (self.date_info.cutoff_start_date <= self.date_info.increase_start_date <= 
                self.date_info.cutoff_end_date)
    
    def get_adjustment_type(self) -> str:
        """Return the type of adjustment being made"""
        if self.is_future_dated():
            return "Future-dated Increase"
        elif self.is_backdated():
            return "Backdated Increase"
        elif self.is_current_period():
            return "Current Period Increase"
        else:
            return "No Adjustment Needed"


def create_sample_calculation():
    """Create a sample calculation using the data from the specs"""
    # Sample data from your specs
    salary_info = SalaryInfo(
        old_monthly_rate=30000,
        new_monthly_rate=40000,
        factor_rate=261
    )
    
    date_info = DateInfo(
        cutoff_start_date=date(2024, 7, 1),
        cutoff_end_date=date(2024, 7, 15),
        increase_start_date=date(2024, 7, 7)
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
    return calculator.calculate_retro()


def create_backdated_test_calculation():
    """Test calculation with backdated increase: June 15 increase, July 1-15 cutoff"""
    salary_info = SalaryInfo(
        old_monthly_rate=30000,
        new_monthly_rate=40000,
        factor_rate=261
    )
    
    date_info = DateInfo(
        cutoff_start_date=date(2024, 7, 1),
        cutoff_end_date=date(2024, 7, 15),
        increase_start_date=date(2024, 6, 15)  # Backdated increase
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
    return calculator.calculate_retro()


if __name__ == "__main__":
    # Test the calculator with sample data
    result = create_sample_calculation()
    print("Sample Calculation Results:")
    print(f"Step 1: Rate Difference = P{result.step1_rate_difference:,.2f}")
    print(f"Step 2: Daily Rate Difference = P{result.step2_daily_rate_difference:,.2f}")
    print(f"Step 3: Active Days Count = {result.step3_active_days_count}")
    print(f"Step 4: Final Adjustment = P{result.step4_final_adjustment:,.2f}")
    print()
    
    # Test backdated increase calculation
    backdated_result = create_backdated_test_calculation()
    print("Backdated Increase Test (June 15 increase, July 1-15 cutoff):")
    print(f"Step 1: Rate Difference = P{backdated_result.step1_rate_difference:,.2f}")
    print(f"Step 2: Daily Rate Difference = P{backdated_result.step2_daily_rate_difference:,.2f}")
    print(f"Step 3: Active Days Count = {backdated_result.step3_active_days_count} (June 15-30)")
    print(f"Step 4: Final Adjustment = P{backdated_result.step4_final_adjustment:,.2f}")
    
    calculator = SalaryRetroCalculator(backdated_result.salary_info, backdated_result.date_info, backdated_result.active_days)
    print(f"Adjustment Type: {calculator.get_adjustment_type()}")
    print(f"Is Backdated: {calculator.is_backdated()}")