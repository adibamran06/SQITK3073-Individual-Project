from functions import (
    authenticate_user,
    calculate_tax,
    get_user_records,
    register_user,
    save_tax_record,
)


def run_test_cases():
  """Executes and saves the 5 mandatory tax calculation test cases."""
  test_cases = [
      {"Case": "T01", "Income": 9000.0, "Relief": 9000.0},
      {"Case": "T02", "Income": 40000.0, "Relief": 9000.0},
      {"Case": "T03", "Income": 65000.0, "Relief": 14000.0},
      {"Case": "T04", "Income": 120000.0, "Relief": 18000.0},
      {"Case": "T05", "Income": 83000.0, "Relief": 12000.0},
  ]

  print("\n--- Processing Mandatory Test Cases (YA 2026) ---")
  results = []

  for tc in test_cases:
    ci, tbr, tr, ftp = calculate_tax(tc["Income"], tc["Relief"])
    record = {
        "UserID": "System_Test",
        "Test Case ID": tc["Case"],
        "Year of Assessment": 2026,
        "Annual Income": tc["Income"],
        "Total Tax Relief": tc["Relief"],
        "Chargeable Income": ci,
        "Tax Before Rebate": tbr,
        "Tax Rebate": tr,
        "Final Tax Payable": ftp,
    }
    results.append(record)
    save_tax_record(record)
    print(
        f"Test {tc['Case']} -> Chargeable: RM{ci:,.2f} | Final Tax:"
        f" RM{ftp:,.2f}"
    )
  print("All test cases successfully calculated and saved to tax_records.csv!\n")


def main():
  # Pre-run and populate test cases automatically on launch
  run_test_cases()

  current_user = None

  while True:
    print("\n==============================================")
    print("   MALAYSIAN TAX INPUT PROGRAM (YA 2026)      ")
    print("==============================================")
    if current_user:
      print(f"Logged in as: User ID -> {current_user}")
      print("1. Calculate Income Tax")
      print("2. View Saved Tax Records")
      print("3. Log out")
      print("4. Exit Program")
    else:
      print("1. Register New User")
      print("2. Log In")
      print("3. Exit Program")

    choice = input("\nEnter your choice: ").strip()

    if current_user is None:
      if choice == "1":
        print("\n--- User Registration ---")
        uid = input("Enter a unique User ID: ").strip()
        ic = input("Enter 12-digit IC Number (without dashes): ").strip()
        success, msg = register_user(uid, ic)
        print(f"\n[Result] {msg}")
        if success:
          print(
              f"Note: Your password is the last 4 digits of your IC ({ic[-4:]})."
          )

      elif choice == "2":
        print("\n--- User Login ---")
        uid = input("Enter User ID: ").strip()
        pwd = input("Enter Password (last 4 digits of IC): ").strip()
        success, msg = authenticate_user(uid, pwd)
        print(f"\n[Result] {msg}")
        if success:
          current_user = uid

      elif choice == "3":
        print("\nThank you for using the Malaysian Tax Input Program. Goodbye!")
        break
      else:
        print("\n[Error] Invalid option. Please try again.")

    else:
      if choice == "1":
        print("\n--- Income Tax Calculation (YA 2026) ---")
        try:
          income = float(input("Enter Annual Income (RM): "))
          relief = float(input("Enter Total Eligible Tax Relief (RM): "))

          if income < 0 or relief < 0:
            print("\n[Error] Monetary values cannot be negative.")
            continue

          ci, tbr, tr, ftp = calculate_tax(income, relief)

          print("\n----------------------------------------")
          print("          TAX CALCULATION RESULTS       ")
          print("----------------------------------------")
          print(f"Annual Income      : RM {income:,.2f}")
          print(f"Total Tax Relief   : RM {relief:,.2f}")
          print(f"Chargeable Income  : RM {ci:,.2f}")
          print(f"Tax Before Rebate  : RM {tbr:,.2f}")
          print(f"Individual Rebate  : RM {tr:,.2f}")
          print(f"Final Tax Payable  : RM {ftp:,.2f}")
          print("----------------------------------------")

          save_choice = (
              input("Do you want to save this record? (y/n): ")
              .strip()
              .lower()
          )
          if save_choice == "y":
            record = {
                "UserID": current_user,
                "Test Case ID": "N/A",
                "Year of Assessment": 2026,
                "Annual Income": income,
                "Total Tax Relief": relief,
                "Chargeable Income": ci,
                "Tax Before Rebate": tbr,
                "Tax Rebate": tr,
                "Final Tax Payable": ftp,
            }
            save_tax_record(record)
            print("\n[Success] Tax record saved successfully to tax_records.csv!")

        except ValueError:
          print(
              "\n[Error] Invalid numeric input. Please enter valid numbers for"
              " income and relief."
          )

      elif choice == "2":
        print(f"\n--- Saved Tax Records for User: {current_user} ---")
        records_df = get_user_records(current_user)
        if records_df is not None and not records_df.empty:
          print(records_df.to_string(index=False))
        else:
          print("No saved records found.")

      elif choice == "3":
        current_user = None
        print("\nLogged out successfully.")

      elif choice == "4":
        print("\nThank you for using the Malaysian Tax Input Program. Goodbye!")
        break
      else:
        print("\n[Error] Invalid option. Please try again.")


if __name__ == "__main__":
  main()