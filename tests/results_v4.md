# Test results - rule base v4.0

**26/26 scenarios passed**

| ID | Scenario | Expected | System output (CF) | Questions | Result |
|---|---|---|---|---|---|
| T01 | Classic safe-account call from 'bank fraud team' | safe_account_scam | safe_account_scam (0.76) | 19 | PASS |
| T02 | Caller claiming to be bank asks for one-time passcode | safe_account_scam | safe_account_scam (0.85) | 20 | PASS |
| T03 | Fake delivery text with link and fee | phishing_scam | phishing_scam (0.63) | 15 | PASS |
| T04 | Fake bank email asking to verify login | phishing_scam | phishing_scam (0.81) | 22 | PASS |
| T05 | Crypto investment advert on social media | investment_scam | investment_scam (0.98) | 16 | PASS |
| T06 | Cold call offering guaranteed bond returns | investment_scam | investment_scam (0.91) | 16 | PASS |
| T07 | Online partner needs money for hospital bill | romance_scam | romance_scam (0.85) | 15 | PASS |
| T08 | 'Pig-butchering': online partner pushes crypto investment | investment_scam, romance_scam | investment_scam (0.77), romance_scam (0.8) | 17 | PASS |
| T09 | Cheap PS5 on marketplace, bank transfer only | purchase_scam | purchase_scam (0.82) | 14 | PASS |
| T10 | Builder's email says bank details changed | invoice_redirection_scam | invoice_redirection_scam (0.9) | 16 | PASS |
| T11 | 'Hi Mum' WhatsApp from new number | family_impersonation_scam | family_impersonation_scam (0.85) | 17 | PASS |
| T12 | Loan approved - pay arrangement fee first | advance_fee_scam | advance_fee_scam (0.85) | 13 | PASS |
| T13 | HMRC call: pay tax debt in gift cards or be arrested | unclassified_scam | unclassified_scam (0.82) | 19 | PASS |
| T14 | Police 'courier' scam: withdraw cash for an officer to collect | safe_account_scam | safe_account_scam (0.72) | 19 | PASS |
| T15 | Seller wants payment by bank transfer, user unsure of price | purchase_scam | purchase_scam (0.6) | 13 | PASS |
| T16 | 'Bank' caller asks you to install remote-access app | safe_account_scam | safe_account_scam (0.9) | 19 | PASS |
| T17 | REAL CASE (interview): ~GBP10/month 'subscription' via Apple Pay, unnoticed 7 months | unauthorised_card_fraud | unauthorised_card_fraud (0.91) | 16 | PASS |
| T18 | Card added to an unknown phone's wallet, one-off payment | unauthorised_card_fraud | unauthorised_card_fraud (0.94) | 16 | PASS |
| T19 | Unrecognised monthly charge, user unsure whether they signed up | unauthorised_card_fraud | unauthorised_card_fraud (0.5) | 16 | PASS |
| N01 | User calls own bank to set up a new savings account | none | none | 15 | PASS |
| N02 | Regular invoice from usual supplier, details unchanged | none | none | 13 | PASS |
| N03 | Supplier changed bank, user phoned them on known number to confirm | none | none | 14 | PASS |
| N04 | Buying from a well-known retailer's sale, paying by card | none | none | 14 | PASS |
| N05 | Bank's genuine app notification, no link, no request | none | none | 17 | PASS |
| N06 | Friend (known number) asks to split restaurant bill | none | none | 12 | PASS |
| N07 | Forgotten free trial converted into a paid subscription | none | none | 16 | PASS |
