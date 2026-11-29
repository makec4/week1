haslo = "hasło12345"
for porownanie in range(3):
	wpisany_tekst = input("podaj swoje hasło: ")
	if haslo == wpisany_tekst:
		print("password correct. Welcome user!")
		break
else:
	print("Wyczerpano 3 próby. Dostęp zablokowany")
