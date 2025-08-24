from skyfly_airlines_6.db.models import SeatClass

class_map = {
    'эконом': SeatClass.economy,
    'комфорт': SeatClass.comfort,
    'бизнес': SeatClass.business,
}