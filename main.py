"""
API Testing Foundations - Main Application
A sample API for learning API testing concepts
"""

from fastapi import FastAPI, HTTPException, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional
import os
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from contextlib import asynccontextmanager

# Database setup
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+pysqlite:///./sql_db.db")
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# Database Models
class ProductDB(Base):
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    description = Column(String)
    price = Column(Float)
    category = Column(String)


# Pydantic Models
class Product(BaseModel):
    name: str
    description: str
    price: float
    category: str

    class Config:
        from_attributes = True


class ProductResponse(Product):
    id: int

    class Config:
        from_attributes = True


# Lifespan context manager
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Create tables
    Base.metadata.create_all(bind=engine)
    
    # Add some sample data if the database is empty
    db = SessionLocal()
    try:
        if db.query(ProductDB).count() == 0:
            sample_products = [
                ProductDB(
                    name="Laptop",
                    description="High-performance laptop for professionals",
                    price=1299.99,
                    category="Electronics"
                ),
                ProductDB(
                    name="Wireless Mouse",
                    description="Ergonomic wireless mouse",
                    price=29.99,
                    category="Electronics"
                ),
                ProductDB(
                    name="Desk Chair",
                    description="Comfortable office chair",
                    price=249.99,
                    category="Furniture"
                ),
                ProductDB(
                    name="Water Bottle",
                    description="Insulated stainless steel water bottle",
                    price=24.99,
                    category="Accessories"
                ),
            ]
            db.add_all(sample_products)
            db.commit()
    finally:
        db.close()
    
    yield
    
    # Shutdown: Clean up if needed
    pass


# Create FastAPI app
app = FastAPI(
    title="API Testing Foundations",
    description="A sample API for learning API testing concepts",
    version="1.0.0",
    lifespan=lifespan
)


# Dependency to get database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Routes
@app.get("/", tags=["Root"])
async def root():
    """Root endpoint returning a welcome message"""
    return {
        "message": "Welcome to the API Testing Foundations API",
        "docs": "/docs",
        "version": "1.0.0"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


@app.get("/products", response_model=List[ProductResponse], tags=["Products"])
async def get_products(
    category: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None
):
    """
    Get all products with optional filtering
    
    - **category**: Filter by product category
    - **min_price**: Filter products with price >= min_price
    - **max_price**: Filter products with price <= max_price
    """
    db = SessionLocal()
    try:
        query = db.query(ProductDB)
        
        if category:
            query = query.filter(ProductDB.category == category)
        if min_price is not None:
            query = query.filter(ProductDB.price >= min_price)
        if max_price is not None:
            query = query.filter(ProductDB.price <= max_price)
        
        products = query.all()
        return products
    finally:
        db.close()


@app.get("/products/{product_id}", response_model=ProductResponse, tags=["Products"])
async def get_product(product_id: int):
    """Get a specific product by ID"""
    db = SessionLocal()
    try:
        product = db.query(ProductDB).filter(ProductDB.id == product_id).first()
        if product is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Product with id {product_id} not found"
            )
        return product
    finally:
        db.close()


@app.post("/products", response_model=ProductResponse, status_code=status.HTTP_201_CREATED, tags=["Products"])
async def create_product(product: Product):
    """Create a new product"""
    db = SessionLocal()
    try:
        db_product = ProductDB(**product.model_dump())
        db.add(db_product)
        db.commit()
        db.refresh(db_product)
        return db_product
    finally:
        db.close()


@app.put("/products/{product_id}", response_model=ProductResponse, tags=["Products"])
async def update_product(product_id: int, product: Product):
    """Update an existing product"""
    db = SessionLocal()
    try:
        db_product = db.query(ProductDB).filter(ProductDB.id == product_id).first()
        if db_product is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Product with id {product_id} not found"
            )
        
        for key, value in product.model_dump().items():
            setattr(db_product, key, value)
        
        db.commit()
        db.refresh(db_product)
        return db_product
    finally:
        db.close()


@app.delete("/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Products"])
async def delete_product(product_id: int):
    """Delete a product"""
    db = SessionLocal()
    try:
        db_product = db.query(ProductDB).filter(ProductDB.id == product_id).first()
        if db_product is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Product with id {product_id} not found"
            )
        
        db.delete(db_product)
        db.commit()
        return None
    finally:
        db.close()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
