from src.services.data_formatter.text_generator.report.nnd_b1_report_formatter import NNDB1ReportFormatter
import json

# Load your actual data
with open(r"src\previous_json\nnd_b1_data.json", 'r') as f:
    current_data = json.load(f)

# Create some mock previous data (you can modify this)
prev_data = {
    "data": [
        {"equipment": "NND (C) #01", "quantity": 0},
        {"equipment": "NND (C) #02", "quantity": 0}, 
        {"equipment": "NND (C) #03", "quantity": 3845},
        {"equipment": "NND (C) #04", "quantity": 2566},
        {"equipment": "NND (A) #01", "quantity": 0},
        {"equipment": "NND (A) #02", "quantity": 0},
        {"equipment": "NND (A) #03", "quantity": 1560},
        {"equipment": "NND (A) #04", "quantity": 4365}
    ],
    "email_timestamp": "2025-10-29 11:56:07"
}

# Create formatter and generate report
# disabled_lines=["01", "02"] - disables lines #01 and #02 for both C and A
# disabled_lines=[] - enables all lines
formatter = NNDB1ReportFormatter(
    current_data=current_data,
    prev_data=prev_data,
    total_target=69100,
    disabled_lines=["01", "02"]  # Disable lines #01 and #02
)

# Generate the report
report = formatter.format_report()

print("=== CURRENT FORMATTER OUTPUT ===")
print("\n🔋 CATHODE REPORT:")
print(report["cathode"])
print("\n⚡ ANODE REPORT:")  
print(report["anode"])
print("\n🏭 TOTAL REPORT:")
print(report["total"])