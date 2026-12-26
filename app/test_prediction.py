
from predict import analyze_complaint

complaint = """
I noticed an unauthorized transaction in my bank account.
I did not make this transaction and my money was stolen.
"""

result = analyze_complaint(complaint)

print("\n========== SupportIQ Analysis ==========")

for key, value in result.items():
    print(f"{key}: {value}")

print("========================================")
