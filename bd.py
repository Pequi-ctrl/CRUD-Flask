import pymysql

def conexion():
    return pymysql.connect(
        host='localhost',
        user='root',
        password='Opv24680.', 
        db='api_test',     
        port=3306          
    )