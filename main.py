import os
import mysql.connector; from mysql.connector import errorcode
import string
restaurant_data= {
   'id': 1, 'day': '2026-11-08', 
}#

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


def parse_order_text(items):
     parts = [part.strip() for part in items.split(",") if part.strip()]

     if ',' in items:
      items_ordered = parts
      resolve_order_items(items_ordered)
      return {'state': "SUCCESS",
              'reply': items_ordered}
     
     else:
      #Se testea con una proteína, un acompañamiento y una bebida 
      items_ordered = items.split(' ')
      

      resolve_order_items(items_ordered)
      
      return {
      'state': 'SUCCESS',
      'reply': items_ordered,
      }
   
def return_price(order_text, restaurant=restaurant_data):
  """
  This method takes a unique price for local or taking the order for house because some restaurants can 
  bill a plain billing independtly what protein you order.
  Returns:
  The price of the order taking into account if it's for eating at restaurant or for home, also returns a message
  indicating where to pay.
  """
  nequi_num = '+57 300 255 3901',
  davi_num = '+57 322 199 2034',
  pay_method_message = f"Puedes pagar al Nequi {nequi_num} o al Daviplata {davi_num}",

  standardized_order = order_text.lower().split()

  if 'llevar' in standardized_order:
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

    print(f"El precio es: {total}\n {pay_method_message}")
    return {
       "reply": f"El total es: {total} \n {pay_method_message }",
       "status": "SUCCESS"}
                 
  elif 'mesa' in standardized_order:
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
      "reply": f"Tú total es ${cursor.fetchone()} \n {pay_method_message}", 
      "status": "SUCCESS"}
  
  else:
    return{ 
       "reply": 'No te he entendido, ¿podrías específicar si es para llevar o para mesa?',
       "status": "FAILED"}

def resolve_order_items(items_ordered):
  """
  This method will prevent for user digitation mistakes. If the user
  entered a wrong id of a menu accidentally it will let him enter them again
  restarting the order.

  This method its supposed to generate placeholders for the dishes id the user request in ask_order() method, 
  and then take advantage of sql list of tuples
  """
  placeholders = ','.join(['%s'] * len(items_ordered))
  items = tuple(items_ordered)
  print(f"DEBUG: El tipo de dato de items es {type(items)}")

  #Check the dishes
  cursor.execute(f""" 
    SELECT id,item_name,category FROM menu_items
    WHERE id IN ({placeholders})"""
    ,(items)) #[('crema de pescado',), ('sancocho de pescado',)]
    
  items = cursor.fetchall() 
  order_formated = format_menu(items) 

  return {"state": "CONFIRMING_ORDER",
          "reply": f"Estos son los platos que pidió, confirmas? \n {order_formated}"}

 

def greet(phone, name="Name"):
   
    greeting = f"Hola, gracias por comunicarte con nosotros \n escribe 'menú' para empezar:"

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

restaurant= {
   'id': 1, 'day': '2026-11-08', 
}#La Llama

def trigger(phone, user_messague):
   pass

def main_flow(phone:str,state:str ='IDLE',user_message: str = "Hola, carta por favor", restaurant:dict=restaurant):   
   """
   This method, gets the restaurant data including id and current day.

    2. Evaluates if the incoming user message have any of the keywords selected:
    -  sí si, calls return_menu(restaurant) method
    -  if not, first greet the client.
    The rest of the method if orchestating the program evaluating the status
    of all methods such as return_price or confirm()
    """
   if state == "IDLE":
      lowercase_message = user_message.lower()
      standarized_messague = lowercase_message.translate(str.maketrans('','', string.punctuation))    
      KEY_WORDS = {'menú','menu','carta','comidas','comida'}
        
      if any(w in standarized_messague for w in KEY_WORDS): 
        cursor.execute(
          "SELECT `names` FROM `restaurants` WHERE `id` = %(restaurant_id)s",
          {"restaurant_id": restaurant["id"]}
          ) 

        row = cursor.fetchone()
        restaurant_name = row[0] if row else None    

        menu_res = return_menu(restaurant, restaurant_name)
     

        if menu_res["status"] != "SUCCESS":
            return {
                    "reply": menu_res["reply"], "state": "MENU_FAILED"}
        
        try:
          update_state(phone, "RETURNING_MENU")
          conn.commit()
          return {"state": "RETURNING_MENU", "reply": menu_res}
        except Exception:
           conn.rollback()
           raise
    
      else:
         return{"state": "KEYWORDS_ERROR", "reply": greet(phone)}       
      
   if state == "RETURNING_MENU":
        """
        Inserts new state and phone, then returns the menu and 'RETURNING_MENU' state. 
        """
        format_res = format_menu(menu_res["menu"])
        try:         
            cursor.execute(
                """
                INSERT INTO conversations (phone, state)
                VALUES (%(phone)s, %(state)s)
                ON DUPLICATE KEY UPDATE state = %(state)s
                """,
                {"phone": phone, "state": state},
            )
            print("se ha logrado el registro de estado")
            conn.commit()
      
            return {
                   "reply": f"{menu_res['reply']}",
                   "ask_order": f"{menu_res["question"]}{menu_res["instruction"]}",
                   "menu": format_res,
                   "state": state, 
                    }

        except Exception:
           conn.rollback()
           raise
        
   if state == "WAITING_ORDER":
          #Returns for Flask the confirmation of  client status update
          try:
               update_state(phone,state)

               print("se ha logrado la actualización del estado")
               return {
                "reply": None,
                "state": state,
                "phone": phone,
              }
          except:
             conn.rollback()
             raise
          
   if state == "CONFIRMING_ORDER":
          #1. Update the state
          try:
             update_state(phone, state)

          except Exception:
            conn.rollback()          


   if state == "TAKEAWAY OR DINE-IN":
      update_state(phone, state)
      return {"reply": "¿Para llevar o para mesa?", "state": "RETURNING_PRICE"}
      
   if state == "RETURNING_PRICE":  
          
           update_state(phone, state)

           price_res = return_price(restaurant)

           if price_res['status'] != 'SUCESS':
              return{
                "reply": price_res['reply'], "state": "RETURNING_PRICE_FAILED"}

           return{
              "reply": price_res["reply"], "state": "PROGRAM END"} 

def format_menu(items: list[tuple[int, str, str]]) -> str:
    categories = {
        "ENTRADA": ("ENTRADAS", []),
        "PROTEÍNA": ("PROTEÍNAS", []),
        "ACOMPAÑAMIENTO": ("ACOMPAÑAMIENTO", []),
        "BEBIDA": ("BEBIDAS", []),
        "SOPAS": ("SOPAS", []),
    }

    for item in items:
        id, name, category = item[0], item[1], item[2]
        section = categories.get(category)
        
        if section is not None:
            bucket = section[1]
            bucket.append(f"{id}:{name}")
      
    sections = [
        f"{title}:\n" + "\n".join(f"- {item}" for item in values)
        for title, values in categories.values() if values
    ]
    
    #Agregarle el "hoy se come rico"
    return "\n\n".join(sections)      

def client_state_checker(phone):
   cursor.execute("""
   SELECT state FROM conversations
   WHERE phone = %(phone)s""",
   {"phone": phone})

   state = cursor.fetchone()
   return state 

def update_state(phone, state):
  try:
    cursor.execute(
                                """
                                INSERT INTO conversations (phone, state)
                                VALUES (%(phone)s, %(state)s)
                                ON DUPLICATE KEY UPDATE state = %(state)s
                                """,
                                {"phone": phone, "state": state},
                            )
  except Exception:
     conn.rollback()