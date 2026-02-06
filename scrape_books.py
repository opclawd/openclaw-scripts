#!/usr/bin/env python3
"""
Scraper para books.toscrape.com
Extrae información de libros de las primeras 5 páginas
"""
import requests
import csv
import os
import re
from html.parser import HTMLParser

class BookParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.books = []
        self.current_book = {}
        self.in_article = False
        self.in_title = False
        self.in_price = False
        self.in_availability = False
        self.in_stock_p = False
        self.current_tag = None
        self.current_attrs = {}
        
    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)
        self.current_tag = tag
        self.current_attrs = attrs_dict
        
        # Detectar artículo de libro
        if tag == 'article' and attrs_dict.get('class') == 'product_pod':
            self.in_article = True
            self.current_book = {}
            
        # Extraer rating desde la clase
        if self.in_article and tag == 'p' and 'class' in attrs_dict:
            classes = attrs_dict['class'].split()
            rating_classes = ['One', 'Two', 'Three', 'Four', 'Five']
            for cls in classes:
                if cls in rating_classes:
                    self.current_book['rating'] = cls
                    break
                    
        # Detectar título (en el atributo title del <a> dentro de h3)
        if self.in_article and tag == 'a' and attrs_dict.get('title'):
            self.current_book['title'] = attrs_dict['title']
            
        # Detectar disponibilidad - buscar clase availability
        if self.in_article and tag == 'p':
            class_attr = attrs_dict.get('class', '')
            if 'availability' in class_attr:
                self.in_stock_p = True
                
        # Detectar precio
        if self.in_article and tag == 'p' and attrs_dict.get('class') == 'price_color':
            self.in_price = True
    
    def handle_data(self, data):
        data = data.strip()
        
        if self.in_article and self.in_price:
            self.current_book['price'] = data
            self.in_price = False
            
        if self.in_article and self.in_stock_p and data:
            if 'stock' in data.lower() or 'available' in data.lower() or 'availability' in data.lower():
                self.current_book['availability'] = data
            elif 'instock' in data.lower() or 'in stock' in data.lower():
                self.current_book['availability'] = 'In stock'
    
    def handle_endtag(self, tag):
        # Cuando cerramos el artículo, guardamos el libro
        if tag == 'article' and self.in_article:
            self.in_article = False
            # Limpiar y asegurar que todas las claves existan
            book = {
                'title': self.current_book.get('title', 'N/A'),
                'price': self.current_book.get('price', 'N/A'),
                'rating': self.current_book.get('rating', 'N/A'),
                'availability': self.current_book.get('availability', 'In stock')
            }
            self.books.append(book)
            self.current_book = {}
            self.in_stock_p = False


def scrape_page(page_num):
    """Scrapea una página específica"""
    url = f"https://books.toscrape.com/catalogue/page-{page_num}.html"
    print(f"Scrapeando página {page_num}...")
    
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.text
    except requests.RequestException as e:
        print(f"Error al obtener página {page_num}: {e}")
        return None


def parse_books(html):
    """Parsea el HTML y extrae los libros"""
    parser = BookParser()
    parser.feed(html)
    return parser.books


def save_to_csv(books, filename):
    """Guarda los libros en un archivo CSV"""
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    
    with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['title', 'price', 'rating', 'availability']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        for book in books:
            writer.writerow(book)
    
    print(f"Guardados {len(books)} libros en {filename}")


def main():
    all_books = []
    
    # Scrapear las primeras 5 páginas
    for page in range(1, 6):
        html = scrape_page(page)
        if html:
            books = parse_books(html)
            all_books.extend(books)
            print(f"  → Extraídos {len(books)} libros de la página {page}")
    
    # Guardar en CSV
    save_to_csv(all_books, 'exports/books.csv')
    
    # Mostrar resumen
    print(f"\n{'='*50}")
    print(f"TOTAL DE LIBROS EXTRAÍDOS: {len(all_books)}")
    print(f"{'='*50}")
    
    # Contar por rating
    ratings = {}
    for book in all_books:
        r = book.get('rating', 'N/A')
        ratings[r] = ratings.get(r, 0) + 1
    
    print("\nDistribución por rating:")
    for rating, count in sorted(ratings.items()):
        print(f"  {rating}: {count} libros")
    
    # Mostrar primeros 5 libros como muestra
    print("\nPrimeros 5 libros:")
    print("-" * 80)
    for i, book in enumerate(all_books[:5], 1):
        print(f"{i}. {book['title']}")
        print(f"   Precio: {book['price']} | Rating: {book['rating']} | Stock: {book['availability']}")
    
    return len(all_books)


if __name__ == '__main__':
    total = main()
    print(f"\nProceso completado exitosamente.")
