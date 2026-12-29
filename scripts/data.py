##data.py

# tool data: 5 monuments (illustrative fees/hours) + 2 start places

MON = {
	"taj_mahal":dict(
		en="Taj Mahal", hi="taj mahal", city = "Agra", year="1632-1653", by="Shah Jahan",
		open="06:00", close="18:30", closed="Friday", fee=dict(indian=50, foreign=1100), xy=(27.175, 78.042)
	),
	"qutub_minar": dict(
		en="Qutub Minar", hi="qutub_minar", city = "Delhi", year="1199-1220", by="Qutub-ud-din Aibak",
		open="07:00", close="17:00", closed="none", fee=dict(indian=35, foreign=550), xy=(28.525, 77.186)
	),
	"red_fort": dict(
		en="Red Fort", hi="qutub_minar", city = "Delhi", year="1639-1648", by="Shah Jahan",
		open="09:30", close="16:30", closed="Monday", fee=dict(indian=35, foreign=500), xy=(28.525, 77.241)
	),
		"india_gate": dict(
		en="India Gate", hi="qutub_minar", city = "Delhi", year="1921-1931", by="Edwin Lutyens",
		open="00:00", close="11:59", closed="none", fee=dict(indian=0, foreign=0), xy=(28.613, 77.230)
	),
		"charminar": dict(
		en="Charminar", hi="qutub_minar", city = "Hyderabad", year="1591", by="Muhammad Quli Qutub Shah",
		open="09:30", close="17:30", closed="none", fee=dict(indian=25, foreign=300), xy=(17.362, 78.457)
	),
}