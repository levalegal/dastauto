from dataclasses import dataclass
from typing import Optional


@dataclass
class Product:
    id: Optional[int]
    name: str
    description: str
    price: float
    quantity: int
    category: str
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    
    @classmethod
    def from_dict(cls, data: dict):
        return cls(
            id=data.get('id'),
            name=data.get('name', ''),
            description=data.get('description', ''),
            price=data.get('price', 0.0),
            quantity=data.get('quantity', 0),
            category=data.get('category', ''),
            created_at=data.get('created_at'),
            updated_at=data.get('updated_at')
        )
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'price': self.price,
            'quantity': self.quantity,
            'category': self.category,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }


@dataclass
class Purchase:
    id: Optional[int]
    product_id: int
    quantity: int
    price: float
    customer_name: str
    purchase_date: Optional[str] = None
    product_name: Optional[str] = None
    category: Optional[str] = None
    
    @classmethod
    def from_dict(cls, data: dict):
        return cls(
            id=data.get('id'),
            product_id=data.get('product_id'),
            quantity=data.get('quantity', 0),
            price=data.get('price', 0.0),
            customer_name=data.get('customer_name', ''),
            purchase_date=data.get('purchase_date'),
            product_name=data.get('product_name'),
            category=data.get('category')
        )

