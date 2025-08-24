from air_travel_bot.db.models import SeatClass

class_map = {
    'эконом': SeatClass.economy,
    'комфорт': SeatClass.comfort,
    'бизнес': SeatClass.business,
}