IMAGE := $(word 2,$(MAKECMDGOALS))

.PHONY: test database viewdb
run:
	@py src\main.py
test:
	@if "$(IMAGE)"=="" (echo Usage: make test image_name.png & exit /b 1)
	@py src\main.py --image imgs\$(IMAGE)
view:
	@py src\main.py --list
add:
	@py src\main.py --add
database:
	@py src\database.py
viewdb:
	@py -c "import sqlite3; conn=sqlite3.connect(r'data\database.db'); rows=conn.execute('SELECT barcode, name, category, price, expiry_date FROM products').fetchall(); print('BARCODE | NAME | CATEGORY | PRICE | EXPIRY DATE'); [print(' | '.join(map(str, row))) for row in rows]; conn.close()"

%:
	@rem