from app import create_app, db
from models import Temple

def populate():
    app = create_app()
    with app.app_context():
        # Ensure tables exist (especially new ones)
        db.create_all()

        if Temple.query.first():
            print("Temples already populated.")
            return

        temples = [
            Temple(name="Kashi Vishwanath Temple", location="Varanasi, UP", description="One of the most famous Hindu temples dedicated to Lord Shiva.", image_url="https://upload.wikimedia.org/wikipedia/commons/thumb/1/15/Kashi_Vishwanath_Temple_Varanasi.jpg/640px-Kashi_Vishwanath_Temple_Varanasi.jpg"),
            Temple(name="Tirupati Balaji", location="Tirumala, AP", description="A landmark Vaishnavite temple dedicated to Lord Venkateswara.", image_url="https://upload.wikimedia.org/wikipedia/commons/thumb/4/4e/Tirumala_090615.jpg/640px-Tirumala_090615.jpg"),
            Temple(name="Vaishno Devi", location="Katra, J&K", description="A holy cave shrine dedicated to Mata Vaishno Devi.", image_url="https://upload.wikimedia.org/wikipedia/commons/thumb/c/cd/Vaishno_Devi_Bhavan.jpg/640px-Vaishno_Devi_Bhavan.jpg"),
            Temple(name="Siddhivinayak Temple", location="Mumbai, MH", description="A famous Lord Ganesha temple.", image_url="https://upload.wikimedia.org/wikipedia/commons/thumb/3/30/Siddhivinayak_Temple_Mumbai.jpg/640px-Siddhivinayak_Temple_Mumbai.jpg"),
            Temple(name="Golden Temple", location="Amritsar, PB", description="The holiest Gurdwara of Sikhism.", image_url="https://upload.wikimedia.org/wikipedia/commons/thumb/9/94/Golden_Temple_India_2.jpg/640px-Golden_Temple_India_2.jpg")
        ]

        db.session.add_all(temples)
        db.session.commit()
        print("Temples populated successfully!")

if __name__ == "__main__":
    populate()
