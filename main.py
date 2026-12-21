import os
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
  cursor.execute( "SELECT names, whatsapp FROM clients" \
                 " WHERE names = %(name)s AND whatsapp = %(whatsapp)s" ,
                 (
                    {"name": client_data["names"], 
                     "whatsapp": client_data["whatsapp"],
                     },
                     ))
  
  results = cursor.fetchall()    
  
  if results == []: 
        query_insert = "INSERT INTO clients (names, whatsapp) VALUES (%s, %s);"
        cursor.execute(query_insert, 
                       {"name": client_data["names"], 
                        "whatsapp": client_data["whatsapp"],
                        },
                          )
        conn.commit() 
     
        return "Client didn't exist, already created"
  
  return "Client already exists"
        
def return_menu(restaurant:dict, restaurant_name): 
     
     #Seleccionar el menú diario
     """According to the restaurant data, I'll put a query for seek a generic restaurant
     menu as 'Special' with a unique price if the case is presented"""

     cursor.execute("""
     SELECT id,item_name, category FROM menu_items 
     WHERE (day = %(restaurant_day)s AND %(restaurant_id)s)
     ORDER BY category 
     """,
     {"restaurant_day": restaurant["day"], "restaurant_id": restaurant["id"]})
    
     is_menu = cursor.fetchall()
     print(is_menu)
     if is_menu:    
       return {
       "reply": f"¡Hoy se come rico en {restaurant_name}! Este es nuestro menú",
       "menu": is_menu,
       "question": "¿Qué deseas pedir?",
       "instruction": "(Coloca tu pedido según los IDs de los productos separados por comas o espacios)",
       "status": "SUCCESS"} 
     
     
     elif not restaurant_name:
              return {
                       "reply": "No se encontró el restaurante.",
                       "status": "FAILED"}
     else:
       return{
         "reply": "sin menú para esta fecha",
        "status": "NO MENU"
      }


def ask_order():
     items_ordered = '54 56 57' #free for user #Se testea con una proteína, un acompañamiento y una bebida 
     items_ordered = tuple(items_ordered.split(' '))
     confirm(items_ordered)
     
     if return_price == 'No te he entendido, ¿podrías específicar si es para llevar o para mesa?':
        items_ordered = input("Coloca los ID's separados por comas o espacios \n: ")
      
     return {
      'status': 'SUCCESS',
      'items_ordered': items_ordered,
     }
   
def return_price(restaurant):
  """
  This method takes a unique price for local or taking the order for house because some restaurants can 
  bill a plain billing independtly what protein you order.
  Returns:
  The price of the order taking into account if it's for eating at restaurant or for home, also returns a messague
  indicating where to pay.
  """
  nequi_num = '+57 300 255 3901',
  davi_num = '+57 322 199 2034',
  pay_method_messague = f"Puedes pagar al Nequi {nequi_num} o al Daviplata {davi_num}",

  #TWILIO SEND 
  print('para llevar o mesa?')
  
  order_text = 'Mesa por favor' #input("Para llevar o para mesa?: ")

  standarized_order = order_text.lower().split()
  if 'llevar' in order_text.lower().split():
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
       "reply": f"El total es: {total} \n {pay_method_messague }",
       "status": "SUCCESS"}
                 
  elif 'mesa' in order_text.lower().split():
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
      "reply": f"Tú total es ${cursor.fetchone()} \n {pay_method_messague}", 
      "status": "SUCCESS"}
  
  else:
    return{ 
       "reply": 'No te he entendido, ¿podrías específicar si es para llevar o para mesa?',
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

  check_in_menu ="SELECT item_name FROM menu_items"
  cursor.execute(f""" 
    SELECT item_name FROM menu_items
    WHERE category = 'ENTRADAS' AND id IN ({formated})
    """,
    items_ordered) #[('crema de pescado',), ('sancocho de pescado',)]
    
  entradas = cursor.fetchall() 
  
  cursor.execute(f"""
    {check_in_menu}
    WHERE category = 'ACOMPAÑAMIENTO' AND id IN ({formated})""",
    items_ordered
    )
  side_dishes= cursor.fetchall()

  cursor.execute(f"""
   {check_in_menu}
   WHERE category = 'BEBIDAS' AND id IN ({formated})""",
   items_ordered)

  bebidas = cursor.fetchall() 
   
  #Objetivo: Hacer que entradas devuelva algo quitando las colum
  print("Entrada(s):")
  
  for row in entradas:
     name = row[0]
     print(f"- {name}")  

  for row in side_dishes:
     name = row[0]
     print(f"- {name}")

  for row in bebidas:
      name = row[0]
      print(f"-{name}")

  return {"status":'SUCCESS'}


def greet(client_data):
    #Client doesn't get a name
    if client_data['names']: 
     greeting = f'Hola {client_data['names']} gracias por comunicarte con nosotros'
    else:
     greeting = f'Hola cliente gracias por comunicarte con nosotros'

    return {
       "reply": greeting,
       "status": "SUCCESS",}        

def ask_for_menu():
   return{
      "reply": "¿Deseas el menú?",
   }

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


#Key data structures


client_data = {
    'names': 'Andrea Gómez',
    'whatsapp': '+573209876543'
}
restaurant= {
   'id': 1, 'day': '2026-11-08', 
}#La Llama



def main_flow(user_messague:str,state='RETURNING_MENU', restaurant=restaurant):   
   """
   This method, gets the restaurant data including id and current day.

    2. Evaluates if the incoming user messague have any of the keywords selected:
    -  sí si, calls return_menu(restaurant) method
    -  if not, first greet the client.
    The rest of the method if orchestating the program evaluating the status
    of all methods such as return_price or confirm()
   """
   
   if state == 'RETURNING_MENU':
     
     lowercase_messague = user_messague.lower()
     print(type(lowercase_messague))
     standarized_messague = lowercase_messague.translate(str.maketrans('','', string.punctuation))
      
     cursor.execute(
     "SELECT `names` FROM `restaurants` WHERE `id` = %(restaurant_id)s",
      {"restaurant_id": restaurant["id"]}
        ) 

     row = cursor.fetchone()
     restaurant_name = row[0] if row else None
     
     KEY_WORDS = {'menú','menu','carta','comidas','comida'}

     if any(w in standarized_messague for w in KEY_WORDS): 
       menu_res = return_menu(restaurant, restaurant_name)
       state = "MENU_RECEIVED"
      
       
       if menu_res["status"] != "SUCCESS":
          return {
                 "reply": menu_res["reply"], "state": "MENU_FAILED"}
       else:
          state = 'MENU_RECEIVED'
      
       if state == "MENU_RECEIVED":
        state = 'WAITING_ORDER'

        return {
           "reply": f"{menu_res["reply"]}\n{menu_res["menu"]}{menu_res["question"]}{menu_res["instruction"]}",
           "state": state,
        }

       if state == "WAITING_ORDER":

        order_res = ask_order()
   
        if order_res["status"] != "SUCCESS":
               return{
                  "reply": order_res["reply"], 
                  "state": "FAILED_ORDER_REQUEST"
               }
        state = "CONFIRMING_ORDER"

        if state == "CONFIRMING_ORDER":
          confirm_res = confirm(order_res['items_ordered'])
        
          if confirm_res['status'] != 'SUCCESS':
            return{
              "reply": order_res,
              }
          else:
              state = "RETURNING_PRICE"
                  
        if state == "RETURNING_PRICE":  
           price_res = return_price(restaurant)

           if price_res['status'] != 'SUCESS':
              return{
                "reply": price_res['reply'],             }
            
      
   else:
     greet(client_data)
     return {
        "reply": None,
        "state": "GREETING_CLIENT"
     }




