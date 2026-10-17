# This shows how the Luhn check changes each digit, one digit at a time.

def show_positions(number_text):
    reversed_text = number_text[::-1]       
    # [::-1] reverses the text: "5660" becomes "0665".
    # Now the LAST digit comes first, so it gets position 0.
    # This is how Luhn counts: from the right.

    for position, ch in enumerate(reversed_text):
        # enumerate gives two things for each round:
        #   position = a counter that starts at 0 (0, 1, 2, 3, ...)
        #   ch       = the character at that position ("0", "6", "6", "5")

        if position % 2 == 1:
        # % gives the remainder after dividing by 2.
        # Remainder 1 means the position is ODD

            value = int(ch)
            value = value * 2
            if value > 9:
                value = value - 9
        else:
            value = int(ch)
        print(position, value)

show_positions("5660")

