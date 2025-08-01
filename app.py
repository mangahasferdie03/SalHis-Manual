from flask import Flask, render_template, request, redirect, url_for, flash
from datetime import datetime, date
from models import SalaryInfo, DateInfo, ActiveDays
from salary_calculator import SalaryRetroCalculator

app = Flask(__name__)
app.secret_key = 'salary_calculator_secret_key'


@app.route('/')
def index():
    """Main page with the real-time salary calculator"""
    return render_template('index.html')


@app.route('/calculate', methods=['POST'])
def calculate():
    """Process the form submission and perform calculations"""
    try:
        # Extract and validate salary information
        old_monthly_rate = float(request.form['old_monthly_rate'].replace(',', ''))
        new_monthly_rate = float(request.form['new_monthly_rate'].replace(',', ''))
        factor_rate = int(request.form['factor_rate'])
        
        # Extract and validate date information
        cutoff_start_date = datetime.strptime(request.form['cutoff_start_date'], '%Y-%m-%d').date()
        cutoff_end_date = datetime.strptime(request.form['cutoff_end_date'], '%Y-%m-%d').date()
        increase_start_date = datetime.strptime(request.form['increase_start_date'], '%Y-%m-%d').date()
        
        # Extract active days information
        active_days = ActiveDays(
            sunday=bool(request.form.get('sunday')),
            monday=bool(request.form.get('monday')),
            tuesday=bool(request.form.get('tuesday')),
            wednesday=bool(request.form.get('wednesday')),
            thursday=bool(request.form.get('thursday')),
            friday=bool(request.form.get('friday')),
            saturday=bool(request.form.get('saturday'))
        )
        
        # Validate inputs
        if old_monthly_rate <= 0 or new_monthly_rate <= 0 or factor_rate <= 0:
            flash('All salary and factor rate values must be positive numbers', 'error')
            return redirect(url_for('index'))
        
        if cutoff_start_date > cutoff_end_date:
            flash('Cutoff start date must be before or equal to cutoff end date', 'error')
            return redirect(url_for('index'))
        
        if not any([active_days.sunday, active_days.monday, active_days.tuesday, 
                   active_days.wednesday, active_days.thursday, active_days.friday, 
                   active_days.saturday]):
            flash('At least one active day must be selected', 'error')
            return redirect(url_for('index'))
        
        # Create data objects
        salary_info = SalaryInfo(old_monthly_rate, new_monthly_rate, factor_rate)
        date_info = DateInfo(cutoff_start_date, cutoff_end_date, increase_start_date)
        
        # Perform calculation
        print(f"=== FLASK APP CALCULATION START ===")
        print(f"Flask received - Increase: {increase_start_date}, Cutoff: {cutoff_start_date} to {cutoff_end_date}")
        calculator = SalaryRetroCalculator(salary_info, date_info, active_days)
        print(f"Flask calculator.is_backdated(): {calculator.is_backdated()}")
        result = calculator.calculate_retro()
        print(f"Flask result - Active days: {result.step3_active_days_count}")
        print(f"=== FLASK APP CALCULATION END ===")
        
        # Determine adjustment type
        adjustment_type = calculator.get_adjustment_type()
        
        return render_template('results.html', result=result, adjustment_type=adjustment_type)
        
    except ValueError as e:
        flash(f'Invalid input format: {str(e)}', 'error')
        return redirect(url_for('index'))
    except Exception as e:
        flash(f'An error occurred during calculation: {str(e)}', 'error')
        return redirect(url_for('index'))


@app.route('/reset')
def reset():
    """Reset the form and return to main page"""
    return redirect(url_for('index'))


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return render_template('index.html'), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    flash('An internal error occurred. Please try again.', 'error')
    return render_template('index.html'), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)