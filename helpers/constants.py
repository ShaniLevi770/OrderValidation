ALLOWED_CURRENCIES = {"USD", "EUR", "ILS"}
ALLOWED_STATUSES = {"NEW", "PAID", "CANCELLED"}
REQUIRED_HEADERS = {
    "order_id",
    "customer_id",
    "amount",
    "currency",
    "status",
    "created_at",
}
