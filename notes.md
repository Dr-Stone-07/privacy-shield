# Week 1: final result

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


.....For doc_07.txt.....

My guess :-
Both phone numbers will come as misses. And email will come as a hit. I think both invoice date and total balance will not come as false alarm.

Results :-
MISSING: phone 077.123.4567
MISSING: phone 011.234.5678
HIT: email a@b.lk

Why it happened :-
- The [ -]? piece can match a space, a dash, or nothing. A dot is none of those. After 077 and 011, the pattern expects a digit, but it sees ., so the match fails. There is no partial match here, which is why there is no false alarm.


.....For doc_08.txt.....

My guess :-
All phone number, Email and nic will come as hits. There will be not misses or false alarms.

Results :-
HIT: phone 0771234567
HIT: email silva_99@mail.example.co.lk
HIT: nic 987654321v

Why it happened :-
- The quotes around the phone: \b needs a letter or digit on one side only. A quote mark is not a letter or digit, so there is an edge between " and 0.
- The NIC at the start of the text: \b also matches at the very start of a text, when the first character is a digit.
- The time 10:30: it has only 4 digits, so no pattern wants it.


.....For doc_09.txt.....

My guess :-
Phone number will be a miss. Email and card will be hits. Postal code will not tracked as false alarm.

Results :-
MISSING: phone 07712
34567
HIT: email saman@example.com
HIT: card 5555 5555 5555 4444

Why it happened :-
- Phone number has a line break at the middle. A line break is not considered in the Pattern. 


.....For doc_10.txt.....

My guess :-
Only email will come as a hit. Tracking Number, Reference ID, Product SKU, Attachment File will come as false alarms. 

Results :-
HIT: email kasun.demo@example.com
FALSE ALARM: phone 0123456789
FALSE ALARM: email report@2026.pdf
FALSE ALARM: nic 202498765432
FALSE ALARM: nic 123456789V

Why it happend :-
- 202498765432: It has 12 digits, which is the new NIC shape.
- 0123456789: It starts with 0 and has 10 digits, which is the local phone shape.
- 123456789V: It has 9 digits and a V, which is the old NIC shape.
- report@2026.pdf: It has some text, an @, and a domain that ends in a letter or digit. Nothing in the email pattern says what the ending must be.


.....Fixes After 10 Docs.....

- Baseline before fixes: hit 22, miss 6, false alarm 6

- Normal phone pattern changes to ---> \b0\d(?:[ .-]?\d){8}\b. The pattern to find +94 numbers were not changed.
After that reults were: hit 25, miss 3, false alarm 6.

- Fix added to identify '+' sign in a email.
After that reults were: hit 26, miss 2, false alarm 5.

- Fix added to phone to identify numbers like (077) 123 4567. New pattern: \(?\b0\d(?:[) .-]{0,2}\d){8}\b
After that results were: hit 27, miss 2, false alarm 5.


# Week 2: PDF redaction

- PyMuPDF: read text, search_for gives a list of boxes, add_redact_annot marks a box, apply_redactions removes the text (once per page), save to a NEW file.

- Bug found: only page 1 was redacted because the code used doc[0]. Fixed with a loop over all pages.

- Metadata (author, creator, dates) is cleared. The original PDFs carried my real name. Never print metadata in logs.

- verify_redaction.py: SAFE on the redacted PDFs, LEAK on the originals (so the test can fail).

- page_to_png and pdf_to_pngs make the preview images.

- Known limit: the verify check can say SAFE if a value is split by a line break in the PDF text.


# Week 3: images and OCR

- Pillow: drew a black box on a screenshot (boxes measured on the saved image).

- OCR (rapidocr): reads the words with their boxes. Default models are about 32 MB and come inside the pip package. OCR needs no internet, but result.vis() does, so it is never used in the app.

- OCR time for one screenshot: about 0.9 seconds. Gray copy gave the same text, so the pipeline uses the color image.

- redact_image: matches each finding to OCR words by position and paints the union of their boxes. It returns the path and a list of what was hidden.

- redact_document(path): text PDF = real redaction, scanned PDF = OCR then a NEW PDF built from the redacted images, image = OCR + black boxes.

- Each hidden item stores page, box, and unit (pt for text PDFs, px for images).

- Test result (5 files): doc_02.pdf (text), scanned_01.pdf (ocr), doc_01_screenshot.png, doc_02_photo.jpg (phone photo), doc_01_half.png. Readable before / after: 7/0, 4/0, 4/0, 4/0, 4/0. PDF metadata empty: True. ALL FILES PASSED.

- Bug found: Windows refused to replace an output PDF that was open in a viewer. Fix: free_output_path picks a free file name.

