from dataclasses import dataclass
from datetime import date
from typing import List


@dataclass
class SalaryInfo:
    old_monthly_rate: float
    new_monthly_rate: float
    factor_rate: int  # Work days per year
    
    def format_currency(self, amount: float) -> str:
        """Format amount with proper comma separation and peso sign"""
        return f"₱{amount:,.2f}".replace('.00', '')


@dataclass
class DateInfo:
    cutoff_start_date: date
    cutoff_end_date: date
    increase_start_date: date
    
    def validate_dates(self) -> bool:
        """Validate that dates are in logical order"""
        return self.cutoff_start_date <= self.cutoff_end_date


@dataclass
class ActiveDays:
    sunday: bool = False
    monday: bool = True
    tuesday: bool = True
    wednesday: bool = True
    thursday: bool = True
    friday: bool = True
    saturday: bool = False
    
    def get_active_weekdays(self) -> List[int]:
        """Return list of active weekday numbers (0=Monday, 6=Sunday)"""
        weekdays = []
        if self.monday: weekdays.append(0)
        if self.tuesday: weekdays.append(1)
        if self.wednesday: weekdays.append(2)
        if self.thursday: weekdays.append(3)
        if self.friday: weekdays.append(4)
        if self.saturday: weekdays.append(5)
        if self.sunday: weekdays.append(6)
        return weekdays


@dataclass
class CalculationResult:
    step1_rate_difference: float
    step2_daily_rate_difference: float
    step3_active_days_count: int
    step4_final_adjustment: float
    
    salary_info: SalaryInfo
    date_info: DateInfo
    active_days: ActiveDays
    
    def format_step1(self) -> dict:
        """Format Step 1: Rate Difference"""
        return {
            'title': 'Step 1: Rate Difference',
            'description': 'New Rate - Old Rate',
            'calculation': f"{self.salary_info.format_currency(self.salary_info.new_monthly_rate)} - {self.salary_info.format_currency(self.salary_info.old_monthly_rate)} = {self.salary_info.format_currency(self.step1_rate_difference)}"
        }
    
    def format_step2(self) -> dict:
        """Format Step 2: Daily Rate Difference"""
        return {
            'title': 'Step 2: Daily Rate Difference',
            'description': '(Rate Difference × 12) ÷ Factor Rate',
            'calculation': f"({self.salary_info.format_currency(self.step1_rate_difference)} × 12) ÷ {self.salary_info.factor_rate} = {self.salary_info.format_currency(self.step2_daily_rate_difference)}"
        }
    
    def format_step3(self) -> dict:
        """Format Step 3: Active Days Count"""
        print(f"=== format_step3() CALLED ===")
        print(f"Increase Date: {self.date_info.increase_start_date}")
        print(f"Cutoff Start: {self.date_info.cutoff_start_date}")
        print(f"Cutoff End: {self.date_info.cutoff_end_date}")
        print(f"Active Days Count: {self.step3_active_days_count}")
        
        # Determine the correct date range based on increase type
        if self.date_info.increase_start_date < self.date_info.cutoff_start_date:
            # Backdated increase: show backdated adjustment period
            from datetime import timedelta
            end_date = self.date_info.cutoff_start_date - timedelta(days=1)
            description = f'Backdated period: {self.date_info.increase_start_date.strftime("%m/%d/%Y")} to {end_date.strftime("%m/%d/%Y")}'
            print(f"BACKDATED DISPLAY: {description}")
        else:
            # Current/future increase: show cutoff period overlap
            start_date = max(self.date_info.increase_start_date, self.date_info.cutoff_start_date)
            description = f'Cutoff period: {start_date.strftime("%m/%d/%Y")} to {self.date_info.cutoff_end_date.strftime("%m/%d/%Y")}'
            print(f"CURRENT/FUTURE DISPLAY: {description}")
        
        result = {
            'title': 'Step 3: Active Days Count',
            'description': description,
            'calculation': f'{self.step3_active_days_count} active days'
        }
        print(f"DISPLAY RESULT: {result}")
        print(f"=== format_step3() END ===")
        return result
    
    def format_step4(self) -> dict:
        """Format Step 4: Final Adjustment Amount"""
        return {
            'title': 'Final Adjustment Amount',
            'description': 'Active Days × Daily Rate Difference',
            'calculation': f'{self.step3_active_days_count} × {self.salary_info.format_currency(self.step2_daily_rate_difference)} = {self.salary_info.format_currency(self.step4_final_adjustment)}',
            'is_final': True
        }