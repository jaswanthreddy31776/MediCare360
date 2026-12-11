import re
from ..models import Medicine

def normalize(text):
    return re.sub(r'[^a-z0-9]+', ' ', text.casefold()).strip()

def matches(text, medicine):
    name = normalize(medicine.name)
    return bool(name and re.search(r'(?<!\w)' + re.escape(name) + r'(?!\w)', normalize(text)))

# Fictional inventory prices and quantities for local demonstration only.
DEMO = [('Dolo 650','Pain relief',35,True),('Dart','Pain relief',40,True),('Cetirizine 10 mg','Allergy',25,True),('ORS','Hydration',20,False),('Vitamin C 500 mg','Supplements',60,False),('Saline nasal spray','Personal care',90,False)]

def seed(db):
    for name,category,price,rx in DEMO:
        if not any(normalize(m.name)==normalize(name) for m in db.all(Medicine)):
            db.add(Medicine(name=name,category=category,price=price,stock=50,requires_prescription=rx,description='Demo inventory; not medical advice.'))
    db.commit()
