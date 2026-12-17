cases = []

while True:
    case_id = input("Enter the case ID: ")
    merchandise = input("Enter the merchandise name: ")
    quantity = int(input("Enter the quantity: "))
    price = float(input("Enter the price: "))
    total_value = quantity * price
    answer = input("Was the merchandise recovered? (yes/no): ")
    loss_value = 0
    if answer.lower() == "yes":
        recovered = True
    else:
        recovered = False
        loss_value = total_value

    print("--- Case Summary ---")
    print(f"Case ID: {case_id}")
    print(f"merchandise = {merchandise}")
    print(f"Quantity = {quantity}")
    print(f"Price = ${price:.2f}")
    print(f"Total Value = ${total_value:.2f}")
    print(f"Recovered: {recovered}")
    print(f"Loss Value = ${loss_value:.2f}")
    case = {
        "case_id": case_id,
        "merchandise": merchandise,
        "quantity": quantity,
        "price": price,
        "total_value": total_value,
        "recovered": recovered,
        "loss_value": loss_value,
    }
    cases.append(case)
   
    another_case = input("Do you want to enter another case? (yes/no): ")
    if another_case.lower() == "no":
         break

print("Cases completed.")
print("Total Cases :", len(cases))
print(cases)
