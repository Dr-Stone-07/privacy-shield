def luhn_check(number_text):
    
    reversed_text = number_text[::-1]

    total = 0

    for position, ch in enumerate(reversed_text):

        if position % 2 == 1:
            value = int(ch)
            value = value * 2
            if value > 9:
                value = value - 9
        else:
            value = int(ch)
        total += value

    return total % 10 == 0

if __name__ == "__main__":
    print(luhn_check("5660"))
    print(luhn_check("1234"))
    print(luhn_check("79927398713"))
    print(luhn_check("79927398710"))
    print(luhn_check("4111111111111111"))
