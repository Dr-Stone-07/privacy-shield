.....For doc_05.txt.....

My guess :- 
My guess is all the types should come as a hit.

Results :- 
MISSING: phone 0112 345 678
HIT: email NIMAL.DEMO@EXAMPLE.COM
HIT: nic 198800000000

Why it happened :- 
- Because my pattern only check number patterns as either +(2) (2) (3) (4) or 0(2) (3) (4). but this new number is in 0(3) (3) (3) pattern

.....For doc_06.txt.....

My guess :- 
Phone and email will come as misses. Card will come as a hit. 

Results :-
MISSING: phone (077) 123-4567
MISSING: email kanthi+shop@example.com
HIT: card 5555-5555-5555-4444
FALSE ALARM: email shop@example.com
FALSE ALARM: card 8847201948301928

Why it happened :-
- My phone pattern allows only digits, a space, or a dash. This text has brackets ( and ). The pattern has no brackets, so nothing matches. This gives only one MISS.

- My email pattern uses [\w.]+ for the name part. That allows letters, digits, _, and ., but not +. So the match starts after the plus sign. Becuase of that it identified email as shop@example.com. Becuase that is the text after '+' sign in the email. The found text is not equal to the label. Therefore one email gives two errors as both missing and false alarm.

- The account number was a FALSE ALARM as a card. 8847201948301928 has 16 digits, so the card regex took it. I expected Luhn to reject it, but it passed. I calculated it by hand, and the total is 90, which ends in 0. This is a “1 in 10” case that: a random number passes Luhn by chance about 1 time in 10. Luhn is a filter, not a proof.
