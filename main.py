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

def connect_ngrok():
    forwarder = ngrok.forward("localhost:8085", authtoken_from_env=True, domain="ashy-depth-dolphin.ngrok-free.dev")
    print(f"Available at: {forwarder.url()}")
connect_ngrok()

@app.route("/recibir-test", methods=["POST"])
def recibir_test():
    resp = MessagingResponse()
    resp.message("¡Hola! Deseas el menú?")
    return str(resp)
  





