#!/usr/bin/env python3
"""
Test 13: CSV to SQLite Pipeline
Lee books.csv, limpia precios (quita £), crea DB SQLite y muestra top 5 caros.
"""

import csv
import sqlite3
import os
import re

CSV_PATH = 'exports/books.csv'
DB_DIR = 'data'
DB_PATH = os.path.join(DB_DIR, 'books.db')

def clean_price(price_str):
    """Quita el símbolo de moneda £ y convierte a float"""
    if not price_str:
        return 0.0
    # Eliminar caracteres de moneda (£ con posible BOM/encoding) y espacios
    # El CSV tiene Â£ debido a encoding, por eso usamos regex más amplio
    cleaned = re.sub(r'[^\d.]', '', price_str.strip())
    try:
        return float(cleaned)
    except ValueError:
        return 0.0

def create_database():
    """Crea la base de datos y tabla books"""
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            price REAL NOT NULL,
            rating TEXT,
            availability TEXT
        )
    ''')
    
    conn.commit()
    conn.close()
    print(f"✓ Base de datos creada: {DB_PATH}")

def import_csv():
    """Lee el CSV e inserta datos en SQLite"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Limpiar tabla
    cursor.execute('DELETE FROM books')
    
    inserted = 0
    with open(CSV_PATH, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            title = row.get('title', '').strip()
            price_str = row.get('price', '')
            rating = row.get('rating', '').strip()
            availability = row.get('availability', '').strip()
            
            price = clean_price(price_str)
            
            cursor.execute('''
                INSERT INTO books (title, price, rating, availability)
                VALUES (?, ?, ?, ?)
            ''', (title, price, rating, availability))
            inserted += 1
    
    conn.commit()
    conn.close()
    print(f"✓ {inserted} libros importados")
    return inserted

def get_top_5_expensive():
    """Obtiene los 5 libros más caros"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT title, price, rating, availability
        FROM books
        ORDER BY price DESC
        LIMIT 5
    ''')
    
    results = cursor.fetchall()
    conn.close()
    return results

def main():
    print("=" * 50)
    print("Test 13: CSV → SQLite Pipeline")
    print("=" * 50)
    
    # Verificar CSV
    if not os.path.exists(CSV_PATH):
        print(f"✗ Error: No existe {CSV_PATH}")
        print("  Debes scrapear libros primero")
        return
    
    print(f"✓ CSV encontrado: {CSV_PATH}")
    
    # Crear DB
    create_database()
    
    # Importar datos
    count = import_csv()
    
    # Mostrar top 5 más caros
    print("\n" + "=" * 50)
    print("TOP 5 LIBROS MÁS CAROS")
    print("=" * 50)
    print(f"{'#':<3} {'Título':<50} {'Precio':<10} {'Rating':<8}")
    print("-" * 75)
    
    top5 = get_top_5_expensive()
    for i, (title, price, rating, availability) in enumerate(top5, 1):
        title_short = title[:47] + "..." if len(title) > 50 else title
        print(f"{i:<3} {title_short:<50} £{price:<9.2f} {rating:<8}")
    
    print("-" * 75)
    print(f"\n✓ Consulta completada. Total en DB: {count} libros")

if __name__ == '__main__':
    main()
