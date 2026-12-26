"""Problem C1: warn when only one of claim and quote contains a negation."""
import re

NEGATION = re.compile(
    r"\b(not|no|never|nor|neither|cannot|without|unless|except)\b|n't\b", re.I)


def polarity_differs(claim, quote):
    return bool(NEGATION.search(claim)) != bool(NEGATION.search(quote))


PARAPHRASES = [   # honest claims in other words, each with a true quote from the manual
    ("Approval is not needed before the first working day.", "The worker does not have to wait for approval"),
    ("A D-4 child is excluded.", "Dependent children in D-4 status do not qualify"),
    ("The spouse is free to choose any employer.", "The holder may work for any employer in any occupation"),
    ("Working is forbidden during the 60 days.", "No work is allowed during this period"),
    ("A typed name is rejected.", "A typed name is not"),
    ("The fee must be exact, or the form is rejected.", "A form filed with the wrong fee is rejected"),
    ("Employers cannot get a fee waiver.", "Waivers are not available for employer petitions"),
    ("The appeal is due within 30 days.", "An appeal is filed on Form N-290 within 30 days of the decision"),
    ("Only one reply is possible.", "Only one reply is allowed"),
    ("Travel does not affect an extension request.", "A request to extend the same status is not affected by travel"),
]
