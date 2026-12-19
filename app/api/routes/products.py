from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_db, require_admin
from app.models import Product, REFUNDABLE_SECTIONS, User
from app.schemas.products import ProductCreate, ProductOut, Section

router = APIRouter(prefix="/products", tags=["products"])


@router.get("", response_model=list[ProductOut])
async def list_products(
    section: Section | None = None,
    game: str | None = None,
    db: Session = Depends(get_db),
) -> list[Product]:
    query = select(Product)
    if section:
        query = query.where(Product.section == section)
    if game:
        query = query.where(Product.game == game)
    return list(db.scalars(query.order_by(Product.id)))


@router.get("/{product_id}", response_model=ProductOut)
async def get_product(product_id: int, db: Session = Depends(get_db)) -> Product:
    product = db.get(Product, product_id)
    if product is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Товар не найден")
    return product


@router.post("", response_model=ProductOut, status_code=status.HTTP_201_CREATED)
async def create_product(
    data: ProductCreate,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
) -> Product:
    product = Product(
        **data.model_dump(), is_refundable=data.section in REFUNDABLE_SECTIONS
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    return product
