import strawberry

from sqlalchemy import select
from strawberry.types import Info

from app.models import Product


# ============================================================
# GraphQL Types
# ============================================================

@strawberry.type
class ProductType:
    id: int
    name: str
    price: float
    category: str
    stock: int


# ============================================================
# GraphQL Input
# ============================================================

@strawberry.input
class ProductInput:
    name: str
    price: float
    category: str
    stock: int


# ============================================================
# Authentication Helper
# ============================================================

def require_authenticated_user(info: Info):

    current_user = info.context.get("current_user")

    if current_user is None:
        raise ValueError(
            "Authentication required"
        )

    return current_user


# ============================================================
# Query Resolvers
# ============================================================

@strawberry.type
class Query:

    @strawberry.field
    async def products(
        self,
        info: Info,
    ) -> list[ProductType]:

        # ----------------------------------------------------
        # Authentication
        # ----------------------------------------------------

        current_user = require_authenticated_user(info)

        # We now have the authenticated user.
        # Example:
        # current_user.username

        # ----------------------------------------------------
        # Database session from GraphQL context
        # ----------------------------------------------------

        db = info.context["db"]

        # ----------------------------------------------------
        # Fetch products
        # ----------------------------------------------------

        result = await db.execute(
            select(Product)
        )

        products = result.scalars().all()

        # ----------------------------------------------------
        # Convert SQLAlchemy models to GraphQL types
        # ----------------------------------------------------

        return [
            ProductType(
                id=product.id,
                name=product.name,
                price=product.price,
                category=product.category,
                stock=product.stock,
            )
            for product in products
        ]


# ============================================================
# Mutation Resolvers
# ============================================================

@strawberry.type
class Mutation:

    @strawberry.mutation
    async def create_product(
        self,
        info: Info,
        input: ProductInput,
    ) -> ProductType:

        # ----------------------------------------------------
        # Authentication
        # ----------------------------------------------------

        current_user = require_authenticated_user(info)

        # The authenticated user is now available.
        # Example:
        # current_user.username

        # ----------------------------------------------------
        # Database session
        # ----------------------------------------------------

        db = info.context["db"]

        # ----------------------------------------------------
        # Mutation-level validation
        # ----------------------------------------------------

        if input.price <= 0:
            raise ValueError(
                "Product price must be greater than 0"
            )

        if input.stock < 0:
            raise ValueError(
                "Product stock cannot be negative"
            )

        # ----------------------------------------------------
        # Create product
        # ----------------------------------------------------

        product = Product(
            name=input.name,
            price=input.price,
            category=input.category,
            stock=input.stock,
        )

        db.add(product)

        await db.commit()

        await db.refresh(product)

        # ----------------------------------------------------
        # Return GraphQL type
        # ----------------------------------------------------

        return ProductType(
            id=product.id,
            name=product.name,
            price=product.price,
            category=product.category,
            stock=product.stock,
        )


# ============================================================
# GraphQL Schema
# ============================================================

schema = strawberry.Schema(
    query=Query,
    mutation=Mutation,
)