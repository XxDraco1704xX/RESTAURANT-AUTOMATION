from http.client import REQUEST_URI_TOO_LONG
from unittest import registerResult

from twilio.rest import Client
from flask import Flask,request, Response
from twilio.twiml.messaging_response import MessagingResponse
from dotenv import load_dotenv
from main import main_flow, parse_order_text,client_state_checker, resolve_order_items, return_price
import os

app = Flask(__name__)
# Encuentra tu Account SID y Auth Token en el Dashboard principal de Twilio

load_dotenv() 
TWILIO_ACCOUNT_SID = os.environ['TWILIO_ACCOUNT_SID']
TWILIO_AUTH_TOKEN = os.environ['TWILIO_AUTH_TOKEN']
NGROK_AUTHTOKEN = os.environ['NGROK_AUTHTOKEN']

client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)

import ngrok
# Download the helper library from https://www.twilio.com/docs/python/install
import os
from twilio.rest import Client


      
@app.route("/recibir-test", methods=["POST", "GET"])
def recibir_test():

    user_message = request.form.get('Body')
    phone = request.form.get('From') 

    if user_message is None:
        return "No messague was found"
    
    main_flow_res = main_flow(phone,'IDLE',user_message)
    current_state = client_state_checker(phone)
      

    if current_state == 'RETURNING_MENU':
      #Returns the menu and the instructions to order
      
      menu_formated =main_flow_res.get('menu') 
      ask_order =main_flow_res.get('ask_order')

      if isinstance(menu_formated, str) and isinstance(ask_order,str):
        to_xml([menu_formated, ask_order])
        
      else:
         raise TypeError(f"ask_order leaked unexpected type: {type(ask_order)}")

      xml_body = str(resp)
      main_flow_res = main_flow(phone, "WAITING_ORDER")
      return Response(xml_body, mimetype="application/xml")
 
    if current_state == 'WAITING_ORDER':
       
       #Update the state in SQL
        main_flow_res = main_flow(phone, 'CONFIRMING_ORDER')
   
        items_ordered = request.form.get('Body')
        parse_result = parse_order_text(items_ordered) # texto -> estructura
        
        #Build the format for confirm the menu. 
        confirmation_menu_formatted = to_xml(resolve_order_items(parse_result['items_ordered'])['reply'])

        print(confirmation_menu_formatted, flush = True)

        if not items_ordered:
                        return {
                        "state": "WAITING_ORDER",
                        "reply_text": to_xml("No entendí bien tu pedido. Dime el número o nombre del plato."),
                         }
        return to_xml(f"""{confirmation_menu_formatted} \n 
                    Mande '1' si quiere confirmar \n
                    Mande '2' si desea corregir""")

            
        

        

    if current_state == "CONFIRMING_ORDER":   
        #Validate if the user confirm or no via message  
        message = request.form.get('Body')        
        print(f"EL usuario un número, tipo de dato del mensaje {type(message)}", flush = True)
       
        if message != '1':            
            #We go back one state
            main_flow(phone, "WAITING_ORDER")
            return to_xml("¿Qué desea pedir?")
            
        main_flow_ = main_flow(phone, "TAKEAWAY OR DINE-IN")
        return to_xml(main_flow_['reply'])
                
    if current_state == "TAKEAWAY OR DINE-IN":
        #Expected 'mesa' o 'llevar' message         
        message = request.form.get('Body')
        main_flow_=main_flow(phone, "RETURNING_PRICE")
        price_res = return_price(message)

        if main_flow_['state'] == 'RETURNING_PRICE_FAILED': 
            return to_xml(price_res['reply'])
        return to_xml(price_res['reply'])
    
    else:
                pass
       
def to_xml(params: str | list | tuple):
    resp = MessagingResponse()
    if type(params) == list | tuple:
      for i in params:
       resp.message(i)
      return Response(xml_body, mimetype="application/xml")
   
    resp.message(params)
    xml_body = str(resp)
    return Response(xml_body, mimetype="application/xml")
    
   
   

if __name__ == '__main__':
  port = 5000
  forwarder = ngrok.forward(f"localhost:{port}", authtoken_from_env=True, domain="ashy-depth-dolphin.ngrok-free.dev")
  print(f"Available at: {forwarder.url() + "/recibir-test"}")
  app.run(host ='127.0.0.1', port=port, debug=False)

"""
Pendings:
- Look if we can get the restaurant name by an interface rather than a local dict
 """
