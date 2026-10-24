.PHONY: run database viewdb
run:
	@py src\main.py
database:
	@py src\database.py
viewdb:
	@py -c "import sqlite3; conn=sqlite3.connect(r'data\database.db'); rows=conn.execute('SELECT barcode, name, category, price, expiry_date FROM products').fetchall(); print('BARCODE | NAME | CATEGORY | PRICE | EXPIRY DATE'); [print(' | '.join(map(str, row))) for row in rows]; conn.close()"