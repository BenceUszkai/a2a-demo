from pydantic import BaseModel
from enum import Enum, StrEnum


class ProductType(StrEnum):
    TABLE = "table"
    CHAIR = "chair"
    DESK = "desk"
    SHELF = "shelf"


class SurfaceFinish(StrEnum):
    RAW = "raw"
    PENETRATING_OIL = "penetrating_oil"
    WAX = "wax"
    LACQUERED = "lacquered"
    PAINTED = "painted"


class WoodType(StrEnum):
    OAK = "oak"
    WALNUT = "walnut"
    BEECH = "beech"
    PINE = "pine"
    MAPLE = "maple"


class Size(StrEnum):
    NORMAL = "normal"
    LARGE = "large"
    EXTRA_LARGE = "extra_large"


class Product(BaseModel):
    name: str
    id: str
    type: ProductType
    finish: SurfaceFinish
    wood: WoodType
    size: Size


class DeliveryMethod(StrEnum):
    DELIVERY = "delivery"
    PICKUP = "pickup"


class ShippingAddress:
    zip: str
    city: str
    street: str
    door_number: int
    country: str


class UserDetails:
    name: str
    email: str


class EnquiryItem:
    product: Product
    quantity: int


class EnquiryStatus(Enum):
    DRAFT = 0
    SUBMITTED = 1
    IN_CLARIFICATION = 2
    WAITING_FOR_USER_INPUT = 3
    WAITING_FOR_CONFIRMATION = 4
    ACCEPTED = 5
    REJECTED = 6


class Enquiry:
    products: list[EnquiryItem]
    delivery_method: DeliveryMethod
    shipping_address: ShippingAddress
    user_details: UserDetails
    id: int
    status: EnquiryStatus


class OrderStatus(StrEnum):
    OPEN = "open"
    IN_PRODUCTION = "in_production"
    READY_FOR_PICKUP = "ready_for_pickup"
    CLOSED = "closed"


class Order(BaseModel):
    id: int
    enquiry_id: int
    accepted_quotation_version_id: int
    supplier_order_id: str
    supplier_task_id: str | None = None
    order_status: OrderStatus
