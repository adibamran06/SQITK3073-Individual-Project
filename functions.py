import os
import pandas as pd


def validate_ic(ic_number):
  """Validates that the IC number is numeric and exactly 12 digits."""
  return ic_number.isdigit() and len(ic_number) == 12


def register_user(user_id, ic_number, users_file="users.csv"):
  """Registers a new user, saving User ID and IC number to CSV."""
  if not validate_ic(ic_number):
    return False, "Invalid IC number. Must be exactly 12 numeric digits."

  # Load existing users or create DataFrame
  if os.path.exists(users_file):
    df_users = pd.read_csv(users_file)
    if user_id in df_users["UserID"].values:
      return False, "User ID already exists. Please choose a different ID."
  else:
    df_users = pd.DataFrame(columns=["UserID", "ICNumber"])

  # Append new user
  new_user = pd.DataFrame({"UserID": [user_id], "ICNumber": [ic_number]})
  df_users = pd.concat([df_users, new_user], ignore_index=True)
  df_users.to_csv(users_file, index=False)
  return True, "Registration successful!"


def authenticate_user(user_id, password, users_file="users.csv"):
  """Authenticates user using User ID and password (last 4 digits of IC)."""
  if not os.path.exists(users_file):
    return False, "No registered users found. Please register first."

  df_users = pd.read_csv(users_file)
  # Ensure UserID is treated as string
  df_users["UserID"] = df_users["UserID"].astype(str)

  user_row = df_users[df_users["UserID"] == str(user_id)]
  if user_row.empty:
    return False, "User ID not found."

  stored_ic = str(user_row["ICNumber"].values[0])
  expected_password = stored_ic[-4:]

  if password == expected_password:
    return True, "Login successful!"
  else:
    return False, "Incorrect password (last 4 digits of IC)."


def calculate_tax(annual_income, total_relief):
  """Calculates Malaysian income tax for YA 2026 based on progressive rates and rebate."""
  # 1. Calculate Chargeable Income (cannot be negative)
  chargeable_income = max(0.0, annual_income - total_relief)

  # 2. Progressive Tax Rate Calculation (YA 2026 brackets)
  tax_brackets = [
      (5000, 0.00),
      (15000, 0.01),  # 5,001 to 20,000 (span 15,000)
      (15000, 0.03),  # 20,001 to 35,000 (span 15,000)
      (15000, 0.06),  # 35,001 to 50,000 (span 15,000)
      (20000, 0.11),  # 50,001 to 70,000 (span 20,000)
      (30000, 0.19),  # 70,001 to 100,000 (span 30,000)
      (300000, 0.25),  # 100,001 to 400,000 (span 300,000)
      (200000, 0.26),  # 400,001 to 600,000 (span 200,000)
      (1400000, 0.28),  # 600,001 to 2,000,000 (span 1,400,000)
      (float("inf"), 0.30),  # Above 2,000,000
  ]

  tax_before_rebate = 0.0
  remaining_income = chargeable_income

  bracket_limits = [5000, 20000, 35000, 50000, 70000, 100000, 400000, 600000, 2000000]
  prev_limit = 0

  for limit, rate in tax_brackets:
    if remaining_income <= 0:
      break
    if limit == float("inf"):
      tax_before_rebate += remaining_income * rate
      break

    taxable_in_band = min(remaining_income, limit - prev_limit)
    tax_before_rebate += taxable_in_band * rate
    remaining_income -= taxable_in_band
    prev_limit = limit

  # 3. Tax Rebate Eligibility (RM400 if chargeable income <= 35,000)
  tax_rebate = 400.0 if chargeable_income <= 35000 else 0.0

  # 4. Final Tax Payable (cannot be negative)
  final_tax_payable = max(0.0, tax_before_rebate - tax_rebate)

  return (
      round(chargeable_income, 2),
      round(tax_before_rebate, 2),
      round(tax_rebate, 2),
      round(final_tax_payable, 2),
  )


def save_tax_record(record_data, records_file="tax_records.csv"):
  """Saves tax records list/dictionary into a Pandas DataFrame and appends to CSV."""
  # Convert incoming data list to DataFrame
  df_new = pd.DataFrame([record_data])

  if os.path.exists(records_file):
    df_existing = pd.read_csv(records_file)
    df_combined = pd.concat([df_existing, df_new], ignore_index=True)
  else:
    df_combined = df_new

  df_combined.to_csv(records_file, index=False)


def get_user_records(user_id, records_file="tax_records.csv"):
  """Retrieves and displays saved tax records for a specific user using pandas."""
  if not os.path.exists(records_file):
    return None

  df = pd.read_csv(records_file)
  df["UserID"] = df["UserID"].astype(str)
  user_records = df[df["UserID"] == str(user_id)]
  return user_records