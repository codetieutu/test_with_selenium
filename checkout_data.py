VALID_CHECKOUT_DATA = {
    "full-name": "Nguyen Duc Ha Nha",
    "address": "33 Nam Cao, Hòa Khánh",
    "city": "Đà Nẵng",
    "zip": "650000",
    "country": "Vietnam",
    "card-number": "4111-1111-1111-1111",
    "card-name": "NGUYEN DUC HA NHA",
    "expiry": "12/29",
    "cvv": "840",
}


VALID_CHECKOUT_CASES = [
    {},
    {"card-number": "4111 1111 1111 1111", "cvv": "1234"},
    {"full-name": "Nguyễn Văn Á-B.", "card-name": "O'Connor Jr."},
    {"card-number": "1234567890123"},       # biên dưới: 13 chữ số
    {"card-number": "1234567890123456789"}, # biên trên: 19 chữ số
]


REQUIRED_FIELD_ERRORS = {
    "full-name": "Full Name is required.",
    "address": "Address is required.",
    "city": "City is required.",
    "zip": "ZIP Code is required.",
    "country": "Country is required.",
    "card-number": "Card Number is required.",
    "card-name": "Name on Card is required.",
    "expiry": "Expiry Date is required.",
    "cvv": "CVV is required.",
}


INVALID_FIELD_CASES = [
    # Full Name & Name on Card
    ("full-name", "A", "Full Name must contain only valid letters (no numbers or special characters)."),
    ("full-name", "Nguyen 123", "Full Name must contain only valid letters (no numbers or special characters)."),
    ("full-name", "Nguyen@A", "Full Name must contain only valid letters (no numbers or special characters)."),
    ("full-name", "---", "Full Name must contain only valid letters (no numbers or special characters)."),
    ("card-name", "B", "Name on Card must contain only valid letters (no numbers or special characters)."),
    ("card-name", "User99", "Name on Card must contain only valid letters (no numbers or special characters)."),

    # Address / City / Country (chỉ khoảng trắng)
    ("address", "   ", "Address is required."),
    ("city", "   ", "City is required."),
    ("country", "   ", "Country is required."),

    # ZIP Code
    ("zip", "70000A", "ZIP Code must contain digits only."),
    ("zip", "700-00", "ZIP Code must contain digits only."),

    # Card Number
    ("card-number", "4111-1111-ABCD-1111", "Card Number must contain only digits (spaces or hyphens allowed)."),
    ("card-number", "123456789012", "Card Number must be between 13 and 19 digits."),
    ("card-number", "12345678901234567890", "Card Number must be between 13 and 19 digits."),

    # Expiry Date
    ("expiry", "1229", "Expiry Date must be in MM/YY format."),
    ("expiry", "1/29", "Expiry Date must be in MM/YY format."),
    ("expiry", "00/29", "Expiry month must be between 01 and 12."),
    ("expiry", "13/29", "Expiry month must be between 01 and 12."),
    ("expiry", "01/20", "Card has expired. Please use a valid expiry date."),

    # CVV
    ("cvv", "12", "CVV must be 3 or 4 digits."),
    ("cvv", "12345", "CVV must be 3 or 4 digits."),
    ("cvv", "12a", "CVV must be 3 or 4 digits."),
]


def make_data(**overrides):
    data = VALID_CHECKOUT_DATA.copy()
    data.update(overrides)
    return data
