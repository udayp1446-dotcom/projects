from fastapi import FastAPI,Depends
from models import Product
from database import SessionLocal, engine
import database_models
from sqlalchemy.orm import Session

app = FastAPI()

database_models.Base.metadata.create_all(bind=engine)


@app.get("/")
def greet():
    return "Welcome to fastapi"

products = [
    Product(id=1, name="Laptop", description="High End Laptop", price=100000, quantity=3),
    Product(id=2, name="Phone", description="Compact Model", price=50000, quantity=9),
    Product(id=3, name="Pen", description="Green Ink Pen", price=500, quantity=1),
    Product(id=4, name="Book", description="SSC CGL", price=1000, quantity=4)
]

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    db=SessionLocal()
    count=db.query(database_models.Product).count

    if count==0:
        for product in products:
            db.add(database_models.Product(**product.model_dump()))
    db.commit()

init_db()

@app.get("/products")
def get_all_products(db: Session = Depends(get_db)):
    db_products= db.query(database_models.Product).all()
    return db_products

@app.get("/product/{id}")
def get_product_by_id(id: int, db: Session = Depends(get_db)):
    '''for product in products:
        if product.id == id:
            return product'''
    db_product =db.query(database_models.Product).filter(database_models.Product.id==id).first()
    if db_product:
        return db_product
    return "Product not found"

@app.post("/products")
def add_product(product: Product, db: Session = Depends(get_db)):
    db.add(database_models.Product(**product.model_dump()))
    db.commit()
    #products.append(product)
    return product



@app.put("/products")
def update_product(id: int, product: Product, db:Session = Depends(get_db)):
    '''for i in range(len(products)):
        if products[i].id == id:
            products[i] = product
            return "Product Added successfully"
    return " No Product Found" '''
    db_product=db.query(database_models.Product).filter(database_models.Product.id==id).first()
    if db_product:
        db_product.name = product.name
        db_product.description = product.description
        db_product.price = product.price
        db_product.quantity=product.quantity
        db.commit()
        return "Product Updated"
    else:
        return "No product found"
"""
@app.delete("/product")
def delete_product(id: int):
    for i in range(len(products)):
        if products[i].id== id:
            del products[i]
            return "Product Deleted"
    return "No Product Found to Delete"""

@app.delete("/products")
def delete_product(id: int, db:Session = Depends(get_db)):
    '''for product in products:
        if product.id== id:
            products.remove(product)
            return "Product Deleted"
    return "No Product Found to Delete"'''
    db_product = db.query(database_models.Product).filter(database_models.Product.id == id).first()
    if db_product:
        db.delete(db_product)
        db.commit()
        return " Product Deleted"
    else:
        return " No product found"