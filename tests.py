from models import Flight

# Қалыпты жағдай: 2 бос орын бар, брондаудан кейін 1 қалады
flight = Flight("AB101", "Астана - Алматы", 2)
assert flight.reserve() is True and flight._seats == 1

# Шеткі жағдай: бос орын жоқ, брондау болмайды, сан теріс болып кетпейді
full_flight = Flight("AB102", "Астана - Шымкент", 0)
assert full_flight.reserve() is False and full_flight._seats == 0

print("OK")
