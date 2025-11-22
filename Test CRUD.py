
#Cod de test pentru operațiile CRUD


import mysql.connector

connection = mysql.connector.connect(
    host="localhost",        
    user="root",    
    password="Lapin$136",
    database="iot_bd" 
)




# Verificarea conexiunii

if connection.is_connected():
    print("Conectat la baza de date!")


#Rulare de interogări

cursor = connection.cursor()

temperature = 39
device_id = 'esp32-002'




cursor.execute(
            "INSERT INTO sensor_readings (temperature, device_id, timestamp) VALUES (%s, %s, NOW())",
            (temperature, device_id)
        )

connection.commit()


cursor.execute("SELECT * FROM sensor_readings")
rows = cursor.fetchall()

for row in rows:
    print(row)

    
cursor.close()
connection.close()







