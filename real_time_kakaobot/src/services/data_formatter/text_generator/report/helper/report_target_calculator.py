from datetime import datetime

class ReportTargetCalculator:
    @staticmethod
    def calculate_target(total_target: int, num_of_equipment: int, current_time : datetime) -> int:
        # Logic : divide total target by number of equipment and starting from 6AM to next day 6AM increase it by result.
        # 6am shouldn't be 0.
        hourly_target = total_target / num_of_equipment / 24
        hour = current_time.hour
        if hour < 6:
            hour += 24  # Treat hours before 6 AM as part of the previous day
        target = int(hourly_target * (hour - 5))  # Since 6 AM is the first hour to count
        return target
    

if __name__ == "__main__":
    # Example usage
    total_target = 69100
    num_of_equipment = 6
    current_time = datetime(2024, 6, 6, 6, 58)  # 2:30 PM
    target = ReportTargetCalculator.calculate_target(total_target, num_of_equipment, current_time)
    print(f"Calculated Target at {current_time.hour}:00 is {target}")