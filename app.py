import os
import time
import mysql.connector; from mysql.connector import errorcode
import string
try:

    conn = mysql.connector.connect(
        host= '127.0.0.1',
        user= 'root',
        password=os.environ['SQL_PASSWORD'],
        database= 'restaurants_automation',  
        auth_plugin = 'mysql_native_password' 
    ) 

    cursor = conn.cursor()
#BLOQUE DE EXCEPCIONES-----
except mysql.connector.Error as err:
   if err.errno == errorcode.ER_ACCESS_DENIED_ERROR:
    print("Something is wrong with your user name or password")
   elif err.errno == errorcode.ER_BAD_DB_ERROR:
    print("Database does not exist")
   else:
     print(err)

def get_or_create_client(client_data):
  cursor.execute( "SELECT id,names, whatsapp FROM clients WHERE names = %s",(client_data["names"],))
  results = cursor.fetchall()    

  if not results: 
        query_insert = "INSERT INTO clients (names, whatsapp) VALUES (%s, %s);"
        cursor.execute(query_insert, (client_data['names'], client_data['whatsapp']))
        conn.commit() 
     
        return "Client didn't exist, already created"
  
  return True
        
def return_menu(restaurant): 
     #Seleccionar el menú diario
     """According to the restaurant data, I'll put a query for seek a generic restaurant
     menu as 'Special' with a unique price if the case is presented"""
   
     #Show menu
     cursor.execute("""
     SELECT names FROM restaurants
     WHERE id = %(restaurant_id)s
     """, {"restaurant_id": restaurant["id"]})
     restaurant_name = cursor.fetchone()

     if restaurant_name is None:
        return {
           "twilio-response": "No se encontró el restaurante.",
           "status": "FAILED"}

     if restaurant["day"] is True:
     
      cursor.execute('''SELECT id,category,item_name FROM menu_items
                    WHERE day=%(restaurant_day)s
                    ''',
                    {"restaurant_day": restaurant["day"]})
     
      menu = cursor.fetchall()
      
      return {
      "twilio-response": f'¡Hoy se come rico en {restaurant_name}! Este es nuestro menú\n{menu}',
      "status": "SUCCESS"} 

     if restaurant["day"] is False:
      return{
         "twilio-response": "sin menú para esta fecha",
         "status": "SUCCESS (no crashes)"
      }

def ask_order():
     items_ordered = '54,56,57' #Se testea con una proteína, un acompañamiento y una bebida 
     items_ordered.split(' ')

     if return_price == 'No te he entendido, ¿podrías específicar si es para llevar o para mesa?':
       items_ordered = input("Coloca los ID's separados por comas\n: ")

     confirm()
     return 'SUCCESS'
def return_price(restaurant):
  """
  This method takes a unique price for local or taking the order for house because some restaurants can 
  bill a plain billing independtly what protein you order.
  Returns:
  The price of the order taking into account if it's for eating at restaurant or for home, also returns a messague
  indicating where to pay.
  """
  nequi_num = '+57 300 255 3901'
  davi_num = '+57 322 199 2034'
  pay_method_messague = f"Puedes pagar al Nequi {nequi_num} o al Daviplata {davi_num}"

  #TWILIO SEND 
  print('para llevar o mesa?')
  
  is_take_away = 'Mesa por favor' #input("Para llevar o para mesa?: ")

  if 'llevar' in is_take_away.lower().split():
    cursor.execute("""
                   SELECT amount FROM prices
                   WHERE sale_type = 'llevar' 
                   AND day_id=%(restaurant_day)s AND restaurant_id = %(restaurant_id)s
                   """,
                   {
                     "restaurant_day": restaurant["day"],
                     "restaurant_id": restaurant["id"],
                   })
    
    total = cursor.fetchall()

    print(f"El precio es: {total}\n {pay_method_messague }")
    return {
       "twilio-response": f"El total es: {total} \n {pay_method_messague }",
       "status": "SUCCESS"}
                 
  elif 'mesa' in is_take_away.lower().split():
    cursor.execute("""
                   SELECT amount FROM prices
                   WHERE sale_type = 'mesa' 
                   AND day_id = %(restaurant_day)s AND restaurant_id = %(restaurant_id)s
                   """,
                   {
                     "restaurant_day": restaurant["day"],
                     "restaurant_id": restaurant["id"],
                   })
   
    return {
      "twilio-response": f"Tú total es ${cursor.fetchone()} \n {pay_method_messague}", 
      "status": "SUCCESS"}
  
  else:
    return{ 
       "twilio-response": 'No te he entendido, ¿podrías específicar si es para llevar o para mesa?',
       "status": "FAILED"}

def confirm(items_ordered):
  """
  This method will prevent for user digitation mistakes. If the user
  entered a wrong id of a menu accidentally it will let him enter them again
  restarting the order.
  This method its supposed to generate placeholders for the dishes id the user request in ask_order() method, 
  and then take advantage of sql list of tuples
  """
 
  formated = ','.join(['%s'] * len(items_ordered))
  index = {
        'item_name': 0
         }
  
  #Revisa las entradas que pidió el usuario

  check_menu ="SELECT item_name FROM menu_items"
  cursor.execute(f""" 
    SELECT item_name FROM menu_items
    WHERE category = 'entrada' AND id IN ({formated})
    """,
    items_ordered) #[('crema de pescado',), ('sancocho de pescado',)]
  
  print(cursor.fetchall())
  entradas = cursor.fetchall() 
  

  side_dishes = cursor.execute(f"""
    {check_menu}
    WHERE id category = 'ACOMPAÑAMIENTO' AND id IN {formated}""",
    items_ordered
    )

  print("Entrada(s):")
  for item_name in entradas:
     name = entradas[item_name] 
     print(f"- {name}")  

  for item in side_dishes:
     name 
    
     return 'SUCCESS'
  
  

client_data = {
    'names': 'Andrea Gómez',
    'whatsapp': '+573209876543'
}
restaurant= {
   'id' : 1, 'day': '2026-11-08',

}
 #Marmita 

user_messague = 'Hola, carta por favor.'
standarized_messague = user_messague.lower()
standarized_messague.translate(str.maketrans('','', string.punctuation))


def greet(standarized_messague, client_data, restaurant):
 get_or_create_client(client_data)
 
 KEY_WORDS = {'menú','menu','carta','comidas','comida'}
 if any(w in standarized_messague.lower() for w in KEY_WORDS): 
    
    #Client doesn't get a name
    if client_data['names']: 
     greeting = f'Hola {client_data['names']} gracias por comunicarte con {restaurant["id"]}'

    else:
     greeting = f'Hola cliente gracias por comunicarte con {restaurant["id"]}'

       #¿Cuál es tú nombre? lógica

    print(greeting)
    return {
       "twilio-response": greeting,
       "status": "SUCCESS",} 
    
       
 else: 
      return  {
         "twilio-response": f'Hola {client_data["names"]}, ¿deseas el menú?',
         "status": "AWAITING_MENU_CONFIRMATION"}

def get_user_menu_request():
   #input de twilio
   menu_request = input('si/no: ')
   if menu_request:
      if 'si' in menu_request.lower().split(' '):
        get_or_create_client(client_data)
      else:
        return 'muchas gracias'      
        #TWILIO CERRAR SESIÓN
   else:
       return 'has mandado un mensaje vacío \n ingresa si quieres el menú o no'

def main_flow(standarized_messague, client_data, restaurant):
   greeting = greet(standarized_messague, client_data, restaurant)
   
   if greeting["status"] != "SUCCESS":
      return greeting

   return return_menu(restaurant)


if __name__ == "__main__":
   print(main_flow(standarized_messague, client_data, restaurant))