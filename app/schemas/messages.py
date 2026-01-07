from enum import Enum

class SuccessMessages(str, Enum):
    ORDER_CREATED = "Order created successfully."
    ORDER_FETCHED = "Order fetched successfully."
    ORDER_UPDATED = "Order updated successfully."
    PRODUCT_CREATED = "Product created successfully."
    PRODUCT_FETCHED = "Product fetched successfully."
    PRODUCT_LIST_FETCHED = "Product list fetched successfully."