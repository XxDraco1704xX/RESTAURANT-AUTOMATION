from unicodedata import category

from twilio.rest import Client
import twilio
from flask import Flask 
from twilio.twiml.messaging_response import MessagingResponse
from dotenv import load_dotenv
from app import * 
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

numbers = {
    "": " ",
}

def formatear_menu(items: list) -> str:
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
        #PROTEÍNAS
        if section is not None:
            bucket = section[1]
            bucket.append(f"{id} - {name}")

    sections = [
        f"{title}:\n" + "\n".join(f"- {item}" for item in values)
        for title, values in categories.values() if values
    ]
    

    return "\n\n".join(sections)
            
      
        
@app.route("/recibir-test", methods=["POST", "GET"])
def recibir_test():
    resp = MessagingResponse() 
    main_flow_res = main_flow('HOLA, cArta, por favor', {
        "id": 1,
        "day": '2026-11-08'
    }) 

    menu_formated = formatear_menu((main_flow_res))
    
    menu_formated = resp.message(menu_formated, mimetype= "application/xml")
    
    print(str(menu_formated))
    return menu_formated




    
if __name__ == '__main__':
    port = 5000
    forwarder = ngrok.forward(f"localhost:{port}", authtoken_from_env=True, domain="ashy-depth-dolphin.ngrok-free.dev")
    print(f"Available at: {forwarder.url() + "/recibir-test"}")
    app.run(host ='127.0.0.1', port=port, debug=False)

