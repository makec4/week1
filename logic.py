age = 20
has_ticket = True
is_student = False
#sam:
if age >= 18 and has_ticket == True:
	print("zniżka przyznana")
if age < 18 or is_student == True:
	print("zniżka uczniowska przyznana")
if is_student == False:
	print("zniżka nie przyznana")
if age <= 25 and age >= 18:
	print("osoba w wieku studenckim")
if has_ticket and (is_student or age >= 18):
	print("warunki spełnione")
#przy pomocy ai:

#if check1 = (age >= 18) and has_ticket ) = True :
#print("zniżka przyznana")
#else:
#print("zniżka nie przyznana")
#if check2 = (age < 18) or  is_student = True:
#print("zniżka przyznana")
#else:
#print("zniżka nie przyznana")
#if check3 = not is_student = False :
#print("zniżka przyznana")
#else:
#print("zniżka nie przyznana")
#if (age > 18) and (age < 25) :
#print("wiek studecki"):
#else:
#print("wiek nie jest studencki")


