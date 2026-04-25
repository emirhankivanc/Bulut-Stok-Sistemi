from flask import Flask, request, jsonify
import psycopg2
import datetime
import socket
import time

app = Flask(__name__)

def get_db_connection():
    # Buradaki host ismi docker-compose'daki servis ismiyle AYNI olmalı
    return psycopg2.connect(host='db_stok', database='stok_db', user='postgres', password='123')

def init_db():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS urunler (
            id SERIAL PRIMARY KEY,
            baslik TEXT NOT NULL,
            aciklama TEXT,
            kategoriDurum TEXT,
            tarihSaat TEXT,
            ekBilgi INTEGER
        );
    ''')
    conn.commit()
    cur.close()
    conn.close()

@app.route('/health')
def health(): return jsonify({"durum": "Sistem Ayakta"}), 200

@app.route('/info')
def info():
    return jsonify({"container": socket.gethostname(), "gelistirici": "Emirhan", "proje": "Stok-Takip"}), 200

@app.route('/add', methods=['POST'])
def add():
    data = request.json
    stok = int(data.get('ekBilgi', 0))
    if stok < 0: return jsonify({"hata": "Stok 0'dan az olamaz!"}), 400
    
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('INSERT INTO urunler (baslik, aciklama, kategoriDurum, tarihSaat, ekBilgi) VALUES (%s, %s, %s, %s, %s)',
                (data['baslik'], data['aciklama'], data['kategoriDurum'], str(datetime.datetime.now()), stok))
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"mesaj": "Eklendi"}), 201

@app.route('/list')
def list_all():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('SELECT * FROM urunler;')
    veriler = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify(veriler), 200

if __name__ == '__main__':
    time.sleep(5) # DB'nin açılmasını bekle
    init_db()
    app.run(host='0.0.0.0', port=5000)