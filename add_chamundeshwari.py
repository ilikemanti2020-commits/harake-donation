from app import create_app, db
from models import Temple

def add_temple():
    app = create_app()
    with app.app_context():
        name = "Shree Chamundeshwari Devi Temple"
        
        # Check if already exists
        existing = Temple.query.filter_by(name=name).first()
        if existing:
            print(f"'{name}' already exists in database.")
            return

        new_temple = Temple(
            name=name,
            location="Mysore, Karnataka",
            description="The Chamundeshwari Temple is a Hindu temple located on the top of Chamundi Hills about 13 km from the palace city of Mysore in the state of Karnataka in India.",
            image_url="Chamundi_Hills.jpg"   
        )
        
        db.session.add(new_temple)
        db.session.commit()
        print(f"Successfully added '{name}'!")

if __name__ == "__main__":
    add_temple()
