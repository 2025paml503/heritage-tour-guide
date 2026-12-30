#data.py

# tool data: 5 monuments (illustrative fees/hours) + 2 start places

MON = {
	"taj_mahal":dict(
		en="Taj Mahal", hi="ताज महल", city = "Agra", year="1632-1653", by="Shah Jahan",
		open="06:00", close="18:30", closed="Friday", fee=dict(indian=50, foreign=1100), lat=27.175, lon=78.042
	),
	"qutub_minar": dict(
		en="Qutub Minar", hi="कुतुब मीनार", city = "Delhi", year="1199-1220", by="Qutub-ud-din Aibak",
		open="07:00", close="17:00", closed="none", fee=dict(indian=35, foreign=550), lat=28.525, lon=77.186
	),
	"red_fort": dict(
		en="Red Fort", hi="लाल किला", city = "Delhi", year="1639-1648", by="Shah Jahan",
		open="09:30", close="16:30", closed="Monday", fee=dict(indian=35, foreign=500), lat=28.656, lon=77.241
	),
	"india_gate": dict(
		en="India Gate", hi="इंडिया गेट", city = "Delhi", year="1921-1931", by="Edwin Lutyens",
		open="00:00", close="11:59", closed="none", fee=dict(indian=0, foreign=0), lat=28.613, lon=77.230
	),
	"charminar": dict(
		en="Charminar", hi="चारमीनार", city = "Hyderabad", year="1591", by="Muhammad Quli Qutub Shah",
		open="09:30", close="17:30", closed="none", fee=dict(indian=25, foreign=300), lat=17.362, lon=78.457
	),
}

# the two places a tour can start from (route planning)
PLACES = {
	"connaught_place": dict(
		en="Connaught Place", hi="कनॉट प्लेस", city="Delhi", lat=28.6315, lon=77.2197
	),
	"new_delhi_station": dict(
		en="New Delhi Railway Station", hi="नई दिल्ली रेलवे स्टेशन", city="Delhi", lat=28.6420, lon=77.2207
	),
}

def mentioned(text):
    """ids of monuments named in a text(English or Hindi name, case insensitive)"""
    t = text.lower()
    return [k for k, m in MON.items() if m["en"].lower() in t or m["hi"] in text or k.replace("_", " ") in t]


if __name__ == "__main__":
    print(mentioned("Plan a route to the red fort and Taj Mahal")) 